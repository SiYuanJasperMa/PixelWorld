import hashlib,json,time
from types import SimpleNamespace
import pytest
from pixelworld.lossless_image_transport import HfImageStore

def entry(data):
    return dict(url='https://hf-mirror.com/datasets/owner/repo/resolve/frozen/object.png',
                sha256=hashlib.sha256(data).hexdigest(),bytes_verified=True)

def test_cdn_uses_verified_bytes_and_preserves_stable_reference(tmp_path,monkeypatch):
    import requests
    data=b'exact original PNG bytes';original=entry(data);calls=[]
    url='https://cdn.example/object?Expires='+str(int(time.time()+3600))
    def get(source,**kwargs):
        calls.append(source);return SimpleNamespace(content=data,url=url,raise_for_status=lambda:None)
    monkeypatch.setattr(requests,'get',get)
    store=HfImageStore(dict(cache_root=str(tmp_path),direct_cdn_delivery=True))
    first=store.delivery_asset(original);second=store.delivery_asset(original)
    assert first['url']==url and second['url']==url and first['stable_url']==original['url']
    assert original['url'].startswith('https://hf-mirror.com/') and len(calls)==1
    assert calls[0].startswith('https://huggingface.co/')

def test_cdn_byte_mismatch_never_becomes_a_valid_url(tmp_path,monkeypatch):
    import requests
    monkeypatch.setattr(requests,'get',lambda *a,**k:SimpleNamespace(content=b'changed',url='https://cdn.example/a',raise_for_status=lambda:None))
    store=HfImageStore(dict(cache_root=str(tmp_path),direct_cdn_delivery=True))
    with pytest.raises(ValueError,match='byte mismatch'):store.delivery_asset(entry(b'original'))
    assert not list(tmp_path.glob('cdn_receipts/*.json'))

def test_expired_cdn_is_refreshed_and_feature_is_opt_in(tmp_path,monkeypatch):
    import requests
    data=b'original';original=entry(data)
    store=HfImageStore(dict(cache_root=str(tmp_path)))
    assert store.delivery_asset(original)==original
    path=tmp_path/'cdn_receipts'/(original['sha256']+'.json');path.parent.mkdir()
    path.write_text(json.dumps(dict(sha256=original['sha256'],bytes_verified=True,url='https://expired.example/a',expires_at=time.time()-1)))
    url='https://cdn.example/a?Expires='+str(int(time.time()+3600))
    monkeypatch.setattr(requests,'get',lambda *a,**k:SimpleNamespace(content=data,url=url,raise_for_status=lambda:None))
    store.spec['direct_cdn_delivery']=True
    assert store.delivery_asset(original)['url']==url
