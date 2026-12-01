"""Render an existing case across models; read only published writer assets."""
from __future__ import annotations
import argparse,csv,hashlib,json,urllib.request
from pathlib import Path


def public_url(value):
    if not value.startswith('https://huggingface.co/datasets/'):
        raise ValueError('Expected a published Hugging Face dataset asset')
    return value


def download(url,cache):
    public_url(url);name=hashlib.sha256(url.encode()).hexdigest()
    target=cache/name
    if not target.exists():
        with urllib.request.urlopen(url,timeout=120) as source,target.with_suffix('.tmp').open('wb')as out:
            while block:=source.read(1024*1024):out.write(block)
        target.with_suffix('.tmp').replace(target)
    return target


def resolve_video(row,cache):
    url=row.get('video_url')
    if not url and row.get('detail_url'):
        detail=json.loads(download(row['detail_url'],cache).read_text())
        candidates=[r for r in detail.get('candidates',[])if r.get('preview_mp4')]
        if candidates:
            url=candidates[-1]['preview_mp4']
            if not url.startswith('https://'):url='https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/data/'+url
    if not url:raise ValueError('Preview not yet published for '+row['model'])
    return url,download(url,cache)


def main():
    import cv2
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index',type=Path,required=True)
    parser.add_argument('--benchmark',required=True)
    parser.add_argument('--case',required=True)
    parser.add_argument('--models',nargs='+',required=True)
    parser.add_argument('--condition')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--times',type=float,nargs='+')
    args=parser.parse_args();condition=args.condition or'main_'+args.benchmark
    rows=list(csv.DictReader(args.index.open()));chosen=[]
    for model in args.models:
        matches=[r for r in rows if(r['benchmark'],r['case_id'],r['model'],r['condition'])==(args.benchmark,args.case,model,condition)]
        if len(matches)!=1:raise ValueError('Expected one indexed case for '+model)
        chosen.append(matches[0])
    args.output.parent.mkdir(parents=True,exist_ok=True);cache=args.output.parent/'.case_asset_cache';cache.mkdir(exist_ok=True)
    n=len(args.times) if args.times else 3
    figure,axes=plt.subplots(len(chosen),n,figsize=(3.3*n,2.05*len(chosen)),squeeze=False)
    sources=[]
    for i,row in enumerate(chosen):
        url,path=resolve_video(row,cache);video=cv2.VideoCapture(str(path));fps=video.get(cv2.CAP_PROP_FPS);frames=int(video.get(cv2.CAP_PROP_FRAME_COUNT));assert fps>0 and frames>0
        times=args.times or[0,(frames-1)/fps/2,(frames-1)/fps]
        sampled=[]
        for j,time in enumerate(times):
            frame=max(0,min(frames-1,round(time*fps)));video.set(cv2.CAP_PROP_POS_FRAMES,frame);ok,image=video.read()
            if not ok:raise ValueError('Could not read frame '+str(frame))
            axes[i,j].imshow(cv2.cvtColor(image,cv2.COLOR_BGR2RGB));axes[i,j].axis('off');axes[i,j].set_title(f'{frame/fps:.2f} s',fontsize=9);sampled.append(frame)
        label={'claude-opus-5-5':'Claude Opus 5.5','gpt62-sol':'GPT-6.2-Sol','gpt62-astra-native':'GPT-6.2-Astra'}.get(row['model'],row['model']);score=row.get('physical_score');quality=row.get('photographic_score')
        if score:label+='\n'+row['physical_metric']+' '+f'{float(score):.3f}'
        if quality:label+='\nAppearance '+f'{float(quality):.2f}'
        axes[i,0].text(-.03,.5,label,transform=axes[i,0].transAxes,ha='right',va='center',fontsize=9)
        video.release();sources.append({'model':row['model'],'condition':condition,'video_url':url,'download_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'frame_indices':sampled,'fps':fps,'preview_is_lossy':True,'physical_source':row.get('physical_source'),'photographic_source':row.get('photographic_source')})
    figure.subplots_adjust(left=.23,right=.99,top=.96,bottom=.02,wspace=.04,hspace=.14)
    figure.savefig(args.output.with_suffix('.png'),dpi=240,bbox_inches='tight');figure.savefig(args.output.with_suffix('.pdf'),bbox_inches='tight')
    args.output.with_suffix('.sources.json').write_text(json.dumps({'benchmark':args.benchmark,'case':args.case,'sources':sources,'generation_or_judge_calls':0},indent=2)+'\n')
    print(json.dumps({'png':str(args.output.with_suffix('.png')),'pdf':str(args.output.with_suffix('.pdf')),'generation_or_judge_calls':0}))


if __name__=='__main__':main()
