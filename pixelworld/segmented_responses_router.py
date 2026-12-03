"""Keep a Responses endpoint stable while durable backend segments fill."""
from __future__ import annotations
import argparse
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import json
from pathlib import Path
import socket
import subprocess
from threading import RLock
import time
from urllib.parse import urlsplit
import uuid
from .provider_completion import DEFAULT_PROVIDER_MAX_REQUEST_BYTES
from .util import atomic_json, utc_now

class SegmentPool:
    def __init__(self, command, log_root: Path, state: Path, key: bytes, max_bytes: int, request_bytes: int):
        self.command, self.root, self.state = command, log_root, state
        self.key, self.max_bytes, self.request_bytes = key, max_bytes, request_bytes
        self.lock = RLock(); self.backends = []; self.current = None
        self.history = json.loads(state.read_text()).get('segments', []) if state.exists() else []
        self.root.mkdir(parents=True, exist_ok=True)

    def status(self, backend):
        target = urlsplit(backend['url']); conn = HTTPConnection(target.hostname, target.port, timeout=8)
        try:
            conn.request('GET', '/ready'); reply = conn.getresponse()
            return json.loads(reply.read())
        finally: conn.close()

    def persist(self):
        atomic_json(self.state, {'schema':'pixelworld-segment-router-v1','updated_utc':utc_now(),
            'current_pid': self.current['process'].pid if self.current else None,
            'current_log_dir': str(self.current['path']) if self.current else None,
            'max_bytes':self.max_bytes,'max_request_bytes':self.request_bytes,
            'segments':self.history+[{'path':str(b['path']),'pid':b['process'].pid,'url':b['url'],
                'retired':b['retired'],'closed':b['process'].poll() is not None,
                'client_streams':b['inflight']} for b in self.backends]})

    def start(self):
        path = self.root/(time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);path.mkdir(mode=0o700)
        keyfile=path/'local.key';keyfile.write_bytes(self.key);keyfile.chmod(0o600)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        command=self.command+['--port',str(port),'--log-dir',str(path),
            '--max-request-bytes',str(self.request_bytes),'--spool-max-bytes',str(self.max_bytes)]
        service_log=self.state.with_name(self.state.stem+'.services.log')
        with service_log.open('ab') as output:
            process=subprocess.Popen(command,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
        backend={'process':process,'path':path,'url':f'http://127.0.0.1:{port}', 'retired':False,'inflight':0}
        self.backends.append(backend)
        for _ in range(40):
            if process.poll() is not None:raise RuntimeError('Responses backend exited during startup')
            try:
                status=self.status(backend)
                if status.get('ready'):
                    storage=status.get('storage')or{}
                    if storage.get('max_bytes')!=self.max_bytes:raise ValueError('backend spool budget mismatch')
                    self.current=backend;self.persist();return backend
            except (OSError,ValueError):pass
            time.sleep(.25)
        raise RuntimeError('Responses backend did not become ready')

    def reap(self):
        for backend in self.backends:
            if not backend['retired'] or backend['inflight'] or backend['process'].poll() is not None:continue
            try:status=self.status(backend).get('storage')or{}
            except OSError:continue
            if status.get('active_reservations')!=0:continue
            backend['process'].terminate()
        self.persist()

    def acquire(self, *, rejected=None):
        with self.lock:
            backend=self.current
            if backend and backend['process'].poll() is not None:
                backend['retired']=True;self.current=None;backend=None
            if backend:
                status=self.status(backend);storage=status.get('storage')or{}
                full=storage.get('draining') or storage.get('used_bytes',0)>=int(self.max_bytes*.85)
                if rejected is backend or full:
                    backend['retired']=True
                    (backend['path']/'.spool_drain').write_text('Retired segment; preserve active requests.\n')
                    backend=None
                elif not status.get('ready'):
                    raise RuntimeError('storage_backpressure: active backend cannot admit a durable request')
            if backend is None:backend=self.start()
            backend['inflight']+=1;self.persist();return backend

    def release(self, backend):
        with self.lock:
            backend['inflight']-=1
            self.reap()

    def refusal(self, body, response):
        path=self.root/'admission_refusals'/uuid.uuid4().hex;path.mkdir(parents=True,mode=0o700)
        (path/'input.json').write_bytes(body);(path/'response.json').write_bytes(response)
        atomic_json(path/'receipt.json',{'upstream_sampling_started':False,'recorded_utc':utc_now()})

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*_):pass
    def authorized(self):return hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+self.server.local_key)
    def error_reply(self,status,message,*,not_sampled=False):
        value={'error':{'message':message}}
        if not_sampled:value['upstream_sampling_started']=False
        body=json.dumps(value).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health':
            body=b'{"ok":true,"adapter":"segmented-responses-router"}'
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        if self.path!='/ready' and not self.authorized():return self.error_reply(401,'Local proxy authentication required')
        backend=None
        try:
            backend=self.server.pool.acquire();target=urlsplit(backend['url']);conn=HTTPConnection(target.hostname,target.port,timeout=15)
            try:
                conn.request('GET',self.path,headers={'Authorization':'Bearer '+self.server.local_key});reply=conn.getresponse();body=reply.read()
                self.send_response(reply.status);self.send_header('Content-Type',reply.getheader('Content-Type','application/json'));self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            finally:conn.close()
        except Exception as error:self.error_reply(503,str(error))
        finally:
            if backend is not None:self.server.pool.release(backend)
    def do_POST(self):
        if not self.authorized():return self.error_reply(401,'Local proxy authentication required',not_sampled=True)
        if self.path not in ('/responses','/v1/responses'):return self.error_reply(404,'Unknown Responses route',not_sampled=True)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if size<=0 or size>self.server.max_request_bytes:return self.error_reply(413,'Request exceeds local size limit',not_sampled=True)
            body=self.rfile.read(size)
            if len(body)!=size:return self.error_reply(400,'Incomplete request body')
        except ValueError:return self.error_reply(400,'Invalid request length')
        sent=False;rejected=None;forwarding_started=False
        for attempt in range(2):
            backend=None;conn=None
            try:
                backend=self.server.pool.acquire(rejected=rejected);target=urlsplit(backend['url']);conn=HTTPConnection(target.hostname,target.port,timeout=None)
                headers={k:v for k,v in self.headers.items() if k.lower() not in ('host','connection','content-length','transfer-encoding')}
                forwarding_started=True
                conn.request('POST',self.path,body=body,headers=headers);reply=conn.getresponse()
                if reply.status==503:
                    refusal=reply.read()
                    try:
                        value=json.loads(refusal);message=value.get('error',{}).get('message','')
                        not_sampled=value.get('upstream_sampling_started') is False
                    except ValueError:message='';not_sampled=False
                    if not_sampled and message.startswith('storage_backpressure:') and attempt==0:
                        self.server.pool.refusal(body,refusal);rejected=backend;continue
                    self.send_response(reply.status);self.send_header('Content-Type',reply.getheader('Content-Type','application/json'));self.send_header('Content-Length',str(len(refusal)));self.end_headers();sent=True;self.wfile.write(refusal);return
                self.send_response(reply.status);self.send_header('Content-Type',reply.getheader('Content-Type','application/octet-stream'))
                if reply.getheader('Content-Length'):self.send_header('Content-Length',reply.getheader('Content-Length'))
                self.send_header('Connection','close');self.end_headers();sent=True
                streaming=(reply.getheader('Content-Type')or'').startswith('text/event-stream')
                while True:
                    chunk=reply.readline() if streaming else reply.read(65536)
                    if not chunk:break
                    self.wfile.write(chunk);self.wfile.flush()
                return
            except (OSError,RuntimeError) as error:
                # No stream replay: bytes or headers already delivered belong
                # to that original response, regardless of its terminal state.
                if not sent:self.error_reply(503,str(error),not_sampled=not forwarding_started)
                return
            finally:
                if conn is not None:conn.close()
                if backend is not None:self.server.pool.release(backend)
                self.close_connection=True

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,required=True);parser.add_argument('--backend-command',type=Path,required=True)
    parser.add_argument('--log-root',type=Path,required=True);parser.add_argument('--state',type=Path,required=True);parser.add_argument('--key-file',type=Path,required=True)
    parser.add_argument('--spool-max-bytes',type=int,default=64*1024**3);parser.add_argument('--max-request-bytes',type=int,default=DEFAULT_PROVIDER_MAX_REQUEST_BYTES)
    args=parser.parse_args();command=json.loads(args.backend_command.read_text())
    if not isinstance(command,list)or not all(isinstance(x,str)for x in command):raise ValueError('backend command must be an argv list')
    key=args.key_file.read_bytes();pool=SegmentPool(command,args.log_root,args.state,key,args.spool_max_bytes,args.max_request_bytes)
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler);server.pool=pool;server.local_key=key.decode().strip();server.max_request_bytes=args.max_request_bytes
    server.serve_forever()
if __name__=='__main__':main()
