"""Optional still-image fetcher from Wikimedia Commons; test all matches before publishing.
Only files labelled CC0 / Public domain in Commons metadata are accepted.
Search cannot guarantee narrative fidelity. Never publish without image review.
"""
import json, os, pathlib, random, re, html, urllib.parse, urllib.request
ROOT=pathlib.Path(__file__).resolve().parent
QUERIES=json.loads((ROOT/'image_queries.json').read_text(encoding='utf-8'))
API="https://commons.wikimedia.org/w/api.php"
USER_AGENT="Jinjin86-Shorts-Prototype/0.1 (open source project, contact via repository)"
def request(url):
    req=urllib.request.Request(url,headers={'User-Agent':USER_AGENT})
    with urllib.request.urlopen(req,timeout=25) as response: return response.read()
def search(query):
    params={'action':'query','format':'json','generator':'search','gsrsearch':query+' filetype:bitmap','gsrnamespace':6,'gsrlimit':15,'prop':'imageinfo','iiprop':'url|mime|extmetadata','iiurlwidth':1000}
    data=json.loads(request(API+'?'+urllib.parse.urlencode(params)).decode('utf-8'))
    pages=list(data.get('query',{}).get('pages',{}).values())
    for page in pages:
        inf=(page.get('imageinfo') or [{}])[0]
        if inf.get('mime') not in ('image/jpeg','image/png'):continue
        meta=inf.get('extmetadata',{})
        short=html.unescape(meta.get('LicenseShortName',{}).get('value','')).strip().lower()
        if short not in ('cc0','public domain','pd','cc-zero'):continue
        url=inf.get('thumburl') or inf.get('url')
        if url:return {'url':url,'source':inf.get('descriptionurl',''),'license':short,'title':page.get('title','')}
    return None
def main():
    manifest={}
    for topic,queries in QUERIES.items():
        folder=ROOT/'assets'/topic;folder.mkdir(parents=True,exist_ok=True)
        manifest[topic]=[]
        for i,query in enumerate(queries):
            path=folder/f'{i:02d}.jpg'
            if path.exists():
                manifest[topic].append({'scene':i,'status':'user-supplied'});continue
            result=search(query)
            if not result:
                manifest[topic].append({'scene':i,'query':query,'status':'not-found'})
                print(f'{topic} {i:02d}: no verified public-domain match, manual image needed')
                continue
            try:
                from PIL import Image
                import io
                data=request(result['url'])
                image=Image.open(io.BytesIO(data)).convert('RGB')
                if min(image.size)<300:raise ValueError('Too small')
                image.save(path,quality=88)
                manifest[topic].append({'scene':i,'query':query,'status':'downloaded',**result})
                print(f'{topic} {i:02d}: downloaded {result["title"]}')
            except Exception as e:
                manifest[topic].append({'scene':i,'status':'error','error':str(e)})
    (ROOT/'image_sources.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    missing=[f'{topic}/{i:02d}.jpg' for topic in QUERIES for i in range(16) if not (ROOT/'assets'/topic/f'{i:02d}.jpg').exists()]
    if missing:raise SystemExit('Missing images: '+', '.join(missing)+'; review and add images manually')
if __name__=='__main__':main()
