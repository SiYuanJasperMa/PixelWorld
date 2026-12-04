import base64,hashlib,io,json
from pathlib import Path
from PIL import Image
import pytest
from pixelworld.lossless_image_transport import replace_inline_images,transport_for_log_directory

def png():
    out=io.BytesIO();Image.new('RGB',(16,16),(255,0,0)).save(out,format='PNG');return out.getvalue()

class Store:
    def __init__(self):self.images=None
    def ensure_images(self,images):
        self.images=images
        return {key:{'sha256':key,'url':'https://example.com/frozen/'+key+'.png','bytes_verified':True}for key in images}

def test_duplicate_images_preserve_text_order_and_exact_bytes():
    data=png();uri='data:image/png;base64,'+base64.b64encode(data).decode()
    before={'messages':[{'role':'user','content':[{'type':'text','text':'original prompt'},{'type':'image_url','image_url':{'url':uri,'detail':'high'}},{'type':'text','text':'between'},{'type':'image_url','image_url':{'url':uri}}]}],'reasoning_effort':'high','max_tokens':128000}
    snapshot=json.dumps(before);store=Store();after,assets=replace_inline_images(before,store)
    assert json.dumps(before)==snapshot and len(store.images)==1 and len(assets)==1
    sha=hashlib.sha256(data).hexdigest();assert store.images[sha][1]==data
    assert [p.get('text')for p in after['messages'][0]['content']]==['original prompt',None,'between',None]
    assert after['messages'][0]['content'][1]['image_url']['detail']=='high'
    assert after['messages'][0]['content'][1]['image_url']['url']==after['messages'][0]['content'][3]['image_url']['url']
    assert after['reasoning_effort']==before['reasoning_effort']and after['max_tokens']==before['max_tokens']

def test_no_inline_images_does_not_publish():
    n={'messages':[{'content':[{'type':'text','text':'data:image/png;base64,plain text stays unchanged'}]}]};store=Store()
    assert replace_inline_images(n,store)==(n,[])and store.images is None

def test_unverified_upload_cannot_be_forwarded():
    class Bad(Store):
        def ensure_images(self,images):return {k:{'sha256':k,'url':'https://example.com/'+k,'bytes_verified':False}for k in images}
    uri='data:image/png;base64,'+base64.b64encode(png()).decode();n={'messages':[{'content':[{'type':'image_url','image_url':{'url':uri}}]}]}
    with pytest.raises(ValueError,match='Unverified'):replace_inline_images(n,Bad())
    assert n['messages'][0]['content'][0]['image_url']['url']==uri

def test_other_log_roots_are_not_affected(tmp_path):
    control=tmp_path/'control';control.mkdir();(control/'lossless_image_transport.local.json').write_text(json.dumps({'enabled':True,'authorized_log_root':str(tmp_path/'authorized'),'publication_authorized':False}))
    native={'messages':[]};assert transport_for_log_directory(native,tmp_path/'another'/'segment')==(native,[])

def test_explicit_publication_authorization_is_required(tmp_path):
    control=tmp_path/'control';control.mkdir();allowed=tmp_path/'allowed';(control/'lossless_image_transport.local.json').write_text(json.dumps({'enabled':True,'authorized_log_root':str(allowed),'publication_authorized':False}))
    with pytest.raises(ValueError,match='authorized'):transport_for_log_directory({'messages':[]},allowed/'segment')
