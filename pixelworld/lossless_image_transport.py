"""Opt-in transport for large inline images, preserving exact image bytes and text."""
from __future__ import annotations
import base64
import copy
import errno
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import time
from urllib.parse import quote, urlparse, parse_qs
import uuid

def persist(path: Path, data: bytes):
    while True:
        try:
            path.parent.mkdir(parents=True,exist_ok=True)
            temp=path.with_name(path.name+'.tmp.'+uuid.uuid4().hex)
            with temp.open('wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
            os.replace(temp,path);return
        except OSError as e:
            if e.errno not in (errno.ENOSPC,errno.EDQUOT,errno.EROFS):raise
            time.sleep(5)

def select_offload_images(native, images, savings, store, limit):
    remaining=len(json.dumps(native).encode())
    selected={}
    ordered=sorted(images,key=lambda key:(not store.has_verified_asset(key),-savings[key]))
    for key in ordered:
        if remaining<=limit:
            break
        if savings[key]>0:
            selected[key]=images[key]
            remaining-=savings[key]
    if remaining>limit:
        raise ValueError('Inline request exceeds the transport limit after lossless offload planning')
    return selected


def replace_inline_images(native, store, *, inline_limit=None):
    converted=copy.deepcopy(native);parts=[];images={};savings={}
    for message in converted.get('messages',[]):
        for part in message.get('content',[]):
            if part.get('type')!='image_url':continue
            value=part.get('image_url');url=value.get('url')if isinstance(value,dict)else value
            if not isinstance(url,str)or not url.startswith('data:image/'):continue
            header,encoded=url.split(',',1)
            if header not in ('data:image/png;base64','data:image/jpeg;base64'):raise ValueError('Only exact PNG/JPEG byte transport is supported')
            data=base64.b64decode(encoded,validate=True);sha=hashlib.sha256(data).hexdigest();mime=header[5:].split(';')[0]
            images[sha]=(mime,data);parts.append((part,sha))
            # Reserve room for a signed CDN URL for every occurrence.
            savings[sha]=savings.get(sha,0)+len(url)-8192
    if not parts:return native,[]
    selected=images if inline_limit is None else select_offload_images(native,images,savings,store,inline_limit)
    if not selected:return native,[]
    assets=store.ensure_images(selected)
    for part,sha in parts:
        if sha not in selected:continue
        asset=assets[sha]
        if asset.get('sha256')!=sha or asset.get('bytes_verified')is not True:raise ValueError('Unverified image transport asset')
        if not asset.get('url','').startswith('https://'):raise ValueError('Image transport requires an immutable public HTTPS URL')
        if isinstance(part['image_url'],dict):part['image_url']['url']=asset['url']
        else:part['image_url']=asset['url']
    if inline_limit is not None and len(json.dumps(converted).encode())>inline_limit:
        raise ValueError('Verified asset URLs exceed the inline transport limit')
    return converted,[assets[sha]for sha in selected]

class HfImageStore:
    def __init__(self,spec):
        self.spec=spec;self.root=Path(spec['cache_root']);self.root.mkdir(parents=True,exist_ok=True)
    def has_verified_asset(self,sha):
        path=self.root/'receipts'/(sha+'.json')
        try:
            entry=json.loads(path.read_text())
        except (OSError,ValueError):
            return False
        return entry.get('sha256')==sha and entry.get('bytes_verified') is True
    def delivery_asset(self,entry):
        """Resolve a verified immutable object to a short-lived CDN read URL."""
        if not self.spec.get('direct_cdn_delivery'):return entry
        import requests
        sha=entry['sha256'];path=self.root/'cdn_receipts'/(sha+'.json')
        if path.exists():
            cached=json.loads(path.read_text())
            if cached.get('sha256')==sha and cached.get('bytes_verified')is True and cached.get('expires_at',0)>time.time()+300:
                return {**entry,'stable_url':entry['url'],'url':cached['url'],'delivery_expires_at':cached['expires_at']}
        stable=entry['url'].replace('https://hf-mirror.com/','https://huggingface.co/',1)
        response=requests.get(stable,timeout=(15,90),proxies={'http':self.spec['http_proxy'],'https':self.spec['http_proxy']}if self.spec.get('http_proxy')else None)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest()!=sha:raise ValueError('CDN image byte mismatch')
        if not response.url.startswith('https://'):raise ValueError('CDN delivery must use HTTPS')
        query=parse_qs(urlparse(response.url).query)
        try:expiry=float(query['Expires'][0])
        except (KeyError,ValueError,TypeError):expiry=time.time()+900
        if expiry<=time.time()+300:raise ValueError('CDN image URL expires too soon')
        receipt={'sha256':sha,'url':response.url,'bytes_verified':True,'expires_at':expiry,'stable_url':entry['url']}
        persist(path,json.dumps(receipt,indent=2).encode())
        return {**entry,'stable_url':entry['url'],'url':receipt['url'],'delivery_expires_at':expiry}
    def ensure_images(self,images):
        from huggingface_hub import HfApi,CommitOperationAdd,hf_hub_download
        from tools.hf_commit_budget import commit
        import requests
        token=Path(self.spec['token_file']).read_text().strip();api=HfApi(token=token);repo=self.spec['repo_id'];prefix=self.spec.get('prefix','transport/images')
        lock=(self.root/'publisher.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
        result={};missing={}
        for sha,(mime,data)in images.items():
            path=self.root/'receipts'/(sha+'.json')
            if path.exists():
                entry=json.loads(path.read_text())
                if entry.get('sha256')==sha and entry.get('bytes_verified')is True:
                    host=self.spec.get('public_image_host','https://huggingface.co')
                    url=host+'/'+entry['url'].split('/',3)[3]
                    if url!=entry['url']:
                        response=requests.get(url,timeout=(15,90),proxies={'http':self.spec['http_proxy'],'https':self.spec['http_proxy']}if self.spec.get('http_proxy')else None);response.raise_for_status()
                        if hashlib.sha256(response.content).hexdigest()!=sha:raise ValueError('Mirror image byte mismatch')
                        entry={**entry,'url':url};persist(path,json.dumps(entry,indent=2).encode())
                    result[sha]=entry;continue
            ext='png'if mime=='image/png'else'jpg';name=prefix+'/'+sha+'.'+ext;local=self.root/'assets'/(sha+'.'+ext)
            persist(local,data);missing[sha]=(name,local,data)
        if missing:
            revision=commit(api,repo_id=repo,repo_type='dataset',operations=[CommitOperationAdd(path_in_repo=n,path_or_fileobj=str(p))for n,p,_ in missing.values()],commit_message='Preserve exact input image bytes for large-request transport').oid
            for sha,(name,local,data)in missing.items():
                fetched=Path(hf_hub_download(repo,name,repo_type='dataset',revision=revision,token=token)).read_bytes()
                if hashlib.sha256(fetched).hexdigest()!=sha:raise ValueError('Transport upload byte mismatch')
                url=self.spec.get('public_image_host','https://huggingface.co')+'/datasets/'+repo+'/resolve/'+revision+'/'+quote(name,safe='/')
                response=requests.get(url,timeout=(15,90),proxies={'http':self.spec['http_proxy'],'https':self.spec['http_proxy']}if self.spec.get('http_proxy')else None);response.raise_for_status()
                if hashlib.sha256(response.content).hexdigest()!=sha:raise ValueError('Anonymous transport image byte mismatch')
                entry={'url':url,'sha256':sha,'bytes':len(data),'revision':revision,'bytes_verified':True,'created_at':time.time()}
                persist(self.root/'receipts'/(sha+'.json'),json.dumps(entry,indent=2).encode());result[sha]=entry
        lock.close()
        if self.spec.get('direct_cdn_delivery'):
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=4)as pool:
                delivered=list(pool.map(self.delivery_asset,result.values()))
            result={entry['sha256']:entry for entry in delivered}
        return result

def reencode_large_pngs(native, minimum_bytes, *, webp_by_source_sha256=None):
    """Re-encode oversized PNGs while verifying identical pixels and dimensions."""
    from PIL import Image

    result=copy.deepcopy(native)
    evidence=[]
    for message in result.get('messages',[]):
        for part in message.get('content',[]):
            if part.get('type')!='image_url':
                continue
            value=part.get('image_url')
            url=value.get('url') if isinstance(value,dict) else value
            prefix='data:image/png;base64,'
            if not isinstance(url,str) or not url.startswith(prefix) or (len(url)-len(prefix))*3//4<minimum_bytes:
                continue
            original=base64.b64decode(url[len(prefix):],validate=True)
            original_sha=hashlib.sha256(original).hexdigest()
            cached=(webp_by_source_sha256 or {}).get(original_sha)
            mime='image/webp' if cached else 'image/png'
            method='pixel_exact_webp_reencode' if cached else 'pixel_exact_png_reencode'
            with Image.open(io.BytesIO(original)) as image:
                if image.format!='PNG' or getattr(image,'n_frames',1)!=1 or image.mode not in ('RGB','RGBA'):
                    continue
                pixels=image.convert('RGBA').tobytes()
                if cached:
                    replacement=Path(cached['path']).read_bytes()
                    if hashlib.sha256(replacement).hexdigest()!=cached['sha256']:
                        raise ValueError('Pre-encoded WebP bytes differ from the recorded digest')
                else:
                    optimized=image.convert('RGB') if image.mode=='RGBA' and image.getchannel('A').getextrema()==(255,255) else image
                    buffer=io.BytesIO()
                    options={name:image.info[name] for name in ('icc_profile','exif') if name in image.info}
                    optimized.save(buffer,format='PNG',optimize=True,**options)
                    replacement=buffer.getvalue()
                if len(replacement)>=len(original):
                    continue
                with Image.open(io.BytesIO(replacement)) as check:
                    expected_format='WEBP' if cached else 'PNG'
                    if (check.format!=expected_format or check.size!=image.size
                            or check.convert('RGBA').tobytes()!=pixels):
                        raise ValueError('Lossless re-encoding changed the decoded input')
                evidence.append({'original_sha256':original_sha,
                                 'transmitted_sha256':hashlib.sha256(replacement).hexdigest(),
                                 'original_bytes':len(original),'transmitted_bytes':len(replacement),
                                 'dimensions':list(image.size),'method':method,'bytes_verified':True})
            encoded='data:'+mime+';base64,'+base64.b64encode(replacement).decode()
            if isinstance(value,dict):
                value['url']=encoded
            else:
                part['image_url']=encoded
    return (result,evidence) if evidence else (native,[])


def transport_for_log_directory(native,log_dir):
    log_dir=Path(log_dir).resolve();spec=None
    for parent in list(log_dir.parents)[:5]:
        candidate=parent/'control/lossless_image_transport.local.json'
        if candidate.is_file():spec=json.loads(candidate.read_text());break
    if not spec or not spec.get('enabled'):return native,[]
    allowed=Path(spec['authorized_log_root']).resolve()
    if log_dir!=allowed and allowed not in log_dir.parents:return native,[]
    minimum_png_size=spec.get('minimum_png_reencode_bytes')
    if minimum_png_size is not None:
        return reencode_large_pngs(native,minimum_png_size,webp_by_source_sha256=spec.get('webp_by_source_sha256'))
    if not spec.get('publication_authorized'):raise ValueError('Image publication has not been authorized')
    size=len(json.dumps(native).encode())
    if size<spec.get('minimum_request_bytes',8*1024*1024):return native,[]
    return replace_inline_images(native,HfImageStore(spec),inline_limit=spec.get('mixed_inline_max_bytes'))
