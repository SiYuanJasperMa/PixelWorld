import base64,hashlib,io,json,time
from types import SimpleNamespace
import pytest
from PIL import Image
from pixelworld.lossless_image_transport import HfImageStore,reencode_large_pngs,replace_inline_images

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


def test_mixed_inline_uses_only_enough_verified_cached_assets():
    original=b'a'*19000
    other=b'b'*26000
    known=hashlib.sha256(original).hexdigest()
    parts=[{'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(raw).decode()}}
           for raw in (original,other,original)]
    native={'messages':[{'role':'user','content':parts+[{'type':'text','text':'same text'}]}]}

    class Store:
        def has_verified_asset(self,key):
            return key==known

        def ensure_images(self,images):
            assert images=={known:('image/png',original)}
            return {known:entry(original)}

    target=70000
    result,assets=replace_inline_images(native,Store(),inline_limit=target)
    assert len(json.dumps(result).encode())<=target
    assert len(assets)==1 and assets[0]['sha256']==known
    converted=result['messages'][0]['content']
    assert converted[0]==converted[2] and converted[0]['image_url']['url']==entry(original)['url']
    assert converted[1:2]==parts[1:2] and converted[3]=={'type':'text','text':'same text'}
    assert parts[0]['image_url']['url'].startswith('data:')


def test_seed_png_reencoding_preserves_dimensions_pixels_and_original_request():
    image=Image.new('RGBA',(128,64),(255,127,43,255))
    source=io.BytesIO()
    image.save(source,format='PNG',compress_level=0)
    prefix='data:image/png;base64,'
    url=prefix+base64.b64encode(source.getvalue()).decode()
    native={'messages':[{'role':'user','content':[
        {'type':'image_url','image_url':{'url':url}},{'type':'text','text':'original prompt'}
    ]}]}
    result,notes=reencode_large_pngs(native,minimum_bytes=1000)
    original=native['messages'][0]['content']
    changed=result['messages'][0]['content']
    assert original[0]['image_url']['url']==url and changed[1]==original[1]
    data=base64.b64decode(changed[0]['image_url']['url'][len(prefix):])
    assert len(data)<len(source.getvalue())
    assert notes[0]['original_sha256']==hashlib.sha256(source.getvalue()).hexdigest()
    assert notes[0]['transmitted_sha256']==hashlib.sha256(data).hexdigest()
    with Image.open(io.BytesIO(data)) as received:
        assert received.size==image.size and received.convert('RGBA').tobytes()==image.tobytes()


def test_seed_uses_preverified_webp_only_for_its_recorded_source(tmp_path):
    img=Image.new('RGBA',(128,64),(10,20,30,255))
    source=io.BytesIO()
    img.save(source,format='PNG',compress_level=0)
    target=tmp_path/'replacement.webp'
    img.convert('RGB').save(target,format='WEBP',lossless=True)
    digest=lambda data:hashlib.sha256(data).hexdigest()
    original=source.getvalue()
    replaced=target.read_bytes()
    native={'messages':[{'content':[{'type':'image_url','image_url':
        {'url':'data:image/png;base64,'+base64.b64encode(original).decode()}}]}]}
    table={digest(original):{'path':str(target),'sha256':digest(replaced)}}
    result,evidence=reencode_large_pngs(native,1,webp_by_source_sha256=table)
    url=result['messages'][0]['content'][0]['image_url']['url']
    assert url=='data:image/webp;base64,'+base64.b64encode(replaced).decode()
    assert evidence[0]['method']=='pixel_exact_webp_reencode'
    Image.new('RGB',img.size,(30,20,10)).save(target,format='WEBP',lossless=True)
    table[digest(original)]['sha256']=digest(target.read_bytes())
    with pytest.raises(ValueError,match='changed the decoded input'):
        reencode_large_pngs(native,1,webp_by_source_sha256=table)
