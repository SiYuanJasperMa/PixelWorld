"""Download indexed observable native traces and verify their recorded hashes."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,re,os
import requests


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--model',action='append',default=[])
    parser.add_argument('--condition',action='append',default=[])
    parser.add_argument('--benchmark',action='append',default=[])
    parser.add_argument('--accepted-only',action='store_true')
    parser.add_argument('--workers',type=int,default=8)
    parser.add_argument('--download',action='store_true',help='Without this flag, print a read-only download plan.')
    args=parser.parse_args()
    records=[json.loads(line) for line in args.index.read_text().splitlines() if line.strip()]
    records=[r for r in records if (not args.model or r['model'] in args.model)
             and (not args.condition or r['condition'] in args.condition)
             and (not args.benchmark or r['benchmark'] in args.benchmark)
             and (not args.accepted_only or r['designated_accepted'])]
    available=[r for r in records if (r.get('trace_available') and r.get('trace_url'))
               or (r.get('text_archive_available') and r.get('text_archive_url'))]
    print(json.dumps({'selected_runs':len(records),'available_traces':len(available),
                      'normal_traces':sum(bool(r.get('trace_available')) for r in available),
                      'observable_text_backfills':sum(not r.get('trace_available') for r in available),
                      'missing_traces':len(records)-len(available)},indent=2))
    if not args.download:return
    if not 1<=args.workers<=32:parser.error('--workers must be between 1 and 32')
    safe=re.compile(r'[A-Za-z0-9_.-]+$')
    tasks={}
    for row in available:
        names=[row['benchmark'],row['model'],row['condition'],row['case'],f'attempt_{row["attempt"]:02d}']
        if not all(safe.fullmatch(x) and x not in ('.','..') for x in names):raise ValueError('Unsafe record identity')
        normal=bool(row.get('trace_available') and row.get('trace_url'))
        url=row['trace_url'] if normal else row['text_archive_url']
        if not url.startswith('https://huggingface.co/datasets/'):raise ValueError('Unexpected archive host')
        expected=row.get('trace_sha256' if normal else 'text_archive_sha256')
        size=row.get('trace_bytes' if normal else 'text_archive_bytes')
        if not expected or not re.fullmatch(r'[a-f0-9]{64}',expected):
            raise ValueError('Archive has no verifiable SHA256')
        if not isinstance(size,int) or size<0:raise ValueError('Archive has no verifiable size')
        folder=args.output.joinpath(*names)
        if normal:target=folder/'trace.tar.gz'
        else:
            archive=row['text_archive_name']
            if not safe.fullmatch(archive):raise ValueError('Unsafe text archive name')
            target=args.output/'_text_archives'/archive
        task=tasks.setdefault(str(target),{'url':url,'target':target,'expected':expected,'size':size,'records':[]})
        if (task['url'],task['expected'],task['size'])!=(url,expected,size):
            raise ValueError('Conflicting archive identity')
        task['records'].append((folder,row))
    print(json.dumps({'distinct_archives':len(tasks),'bytes':sum(t['size'] for t in tasks.values())}))
    def fetch(task):
        url=task['url'];target=task['target'];expected=task['expected'];size=task['size']
        target.parent.mkdir(parents=True,exist_ok=True)
        def matches(path):
            if not path.exists() or (size is not None and path.stat().st_size!=size):return False
            digest=hashlib.sha256()
            with path.open('rb') as f:
                for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
            return expected is not None and digest.hexdigest()==expected
        reused=matches(target)
        if not reused:
            temp=target.with_suffix('.gz.part');digest=hashlib.sha256();total=0
            with requests.get(url,stream=True,timeout=(20,120)) as reply:
                reply.raise_for_status()
                with temp.open('wb') as f:
                    for block in reply.iter_content(1024*1024):
                        f.write(block);digest.update(block);total+=len(block)
                    f.flush();os.fsync(f.fileno())
            if total!=size:raise ValueError('Truncated trace')
            if digest.hexdigest()!=expected:raise ValueError('Trace SHA mismatch')
            temp.replace(target)
        for folder,row in task['records']:
            folder.mkdir(parents=True,exist_ok=True)
            manifest={**row,'downloaded_archive':os.path.relpath(target,folder),
                      'downloaded_archive_sha256':expected,'downloaded_archive_bytes':size}
            (folder/'record.json').write_text(json.dumps(manifest,indent=2)+'\n')
        return 'reused' if reused else 'downloaded'
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for index,result in enumerate(pool.map(fetch,tasks.values()),1):
            if index%20==0 or index==len(tasks):print(f'{index}/{len(tasks)} verified archives saved')


if __name__=='__main__':main()
