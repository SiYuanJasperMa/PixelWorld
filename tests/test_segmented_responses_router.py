from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread,Event
import json
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pixelworld.segmented_responses_router import Handler

class Pool:
    def __init__(self,targets):self.targets=targets;self.calls=0;self.refusals=[];self.released=[]
    def acquire(self,*,rejected=None):
        selected=self.targets[1] if rejected else self.targets[0]
        self.calls+=1;return selected
    def release(self,backend):self.released.append(backend)
    def refusal(self,body,response):self.refusals.append((body,response))

def serve(cls):
    server=ThreadingHTTPServer(('127.0.0.1',0),cls)
    Thread(target=server.serve_forever,daemon=True).start();return server

def router(pool):
    server=serve(Handler);server.pool=pool;server.local_key='test-key';server.max_request_bytes=1024
    return server

def request(server,body):
    req=Request(f'http://127.0.0.1:{server.server_port}/v1/responses',data=body,
        headers={'Authorization':'Bearer test-key','Content-Type':'application/json'})
    return urlopen(req,timeout=10)

def test_only_pre_sampling_storage_refusal_replays_exact_body():
    seen=[]
    class Refusal(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            seen.append(self.rfile.read(int(self.headers['Content-Length'])))
            data=b'{"error":{"message":"storage_backpressure: no upstream sampling"},"upstream_sampling_started":false}'
            self.send_response(503);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    class Success(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            seen.append(self.rfile.read(int(self.headers['Content-Length'])))
            data=b'{"id":"resp_success","status":"completed"}'
            self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    a,b=serve(Refusal),serve(Success);pool=Pool([{'url':f'http://127.0.0.1:{s.server_port}'}for s in [a,b]]);front=router(pool)
    body=b'{"model":"frozen-model","reasoning":{"effort":"high"},"input":"unchanged"}'
    try:
        assert json.loads(request(front,body).read())['id']=='resp_success'
        assert seen==[body,body] and pool.refusals[0][0]==body and pool.calls==2
    finally:
        for s in [front,a,b]:s.shutdown();s.server_close()

def test_partial_stream_is_never_replayed():
    class Partial(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length']))
            self.send_response(200);self.send_header('Content-Type','text/event-stream');self.send_header('Connection','close');self.end_headers()
            self.wfile.write(b'event: response.output_text.delta\ndata: {"delta":"already sampled"}\n\n');self.wfile.flush();self.close_connection=True
    a=serve(Partial);pool=Pool([{'url':f'http://127.0.0.1:{a.server_port}'}]*2);front=router(pool)
    try:
        assert b'already sampled' in request(front,b'{"input":"x"}').read()
        assert pool.calls==1 and pool.refusals==[]
    finally:
        for s in [front,a]:s.shutdown();s.server_close()

def test_upstream_service_error_is_not_replayed():
    class Failure(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length']))
            data=b'{"error":{"message":"upstream service unavailable"}}'
            self.send_response(503);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    a=serve(Failure);pool=Pool([{'url':f'http://127.0.0.1:{a.server_port}'}]*2);front=router(pool)
    try:
        try:request(front,b'{"input":"x"}')
        except HTTPError as error:assert error.code==503
        else:assert False,'Expected the original upstream failure'
        assert pool.calls==1 and pool.refusals==[]
    finally:
        for s in [front,a]:s.shutdown();s.server_close()

def test_new_backend_does_not_interrupt_old_stream():
    started,finish=Event(),Event()
    class Pending(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length']));self.send_response(200)
            self.send_header('Content-Type','text/event-stream');self.send_header('Connection','close');self.end_headers()
            self.wfile.write(b': old request alive\n\n');self.wfile.flush();started.set();finish.wait(5)
            self.wfile.write(b'event: response.completed\ndata: {"id":"old"}\n\n');self.wfile.flush();self.close_connection=True
    class New(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length']));data=b'{"id":"new"}'
            self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    a,b=serve(Pending),serve(New);pool=Pool([{'url':f'http://127.0.0.1:{s.server_port}'}for s in [a,b]]);front=router(pool);result=[]
    reader=Thread(target=lambda:result.append(request(front,b'{"input":"old"}').read()));reader.start()
    try:
        assert started.wait(3);pool.targets[0]=pool.targets[1]
        assert json.loads(request(front,b'{"input":"new"}').read())['id']=='new'
        assert reader.is_alive();finish.set();reader.join(3)
        assert b'"id":"old"'in result[0]
    finally:
        finish.set()
        for s in [front,a,b]:s.shutdown();s.server_close()

def test_post_sampling_storage_failure_is_not_replayed():
    class Failure(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length']))
            data=b'{"error":{"message":"storage_backpressure: response could not be saved"},"upstream_sampling_started":true}'
            self.send_response(503);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    a=serve(Failure);pool=Pool([{'url':f'http://127.0.0.1:{a.server_port}'}]*2);front=router(pool)
    try:
        try:request(front,b'{"input":"x"}')
        except HTTPError as error:assert error.code==503
        else:assert False,'Expected the original storage failure'
        assert pool.calls==1 and pool.refusals==[]
    finally:
        for s in [front,a]:s.shutdown();s.server_close()
