"""Importa a wiki antiga (HTML único) para content/ e assets/img/. Uso: importar.py PASTA_DA_WIKI_ANTIGA"""
import re,sys,json,base64,hashlib,io,urllib.request,pathlib,concurrent.futures as cf
from PIL import Image
src=pathlib.Path(sys.argv[1]);root=pathlib.Path(__file__).resolve().parent.parent;img=root/'assets/img'
urls={}
def save(data,size=None):
    im=Image.open(io.BytesIO(data));im.load();n=hashlib.sha1(data).hexdigest()[:10]+'.webp'
    if not (img/n).exists():im.convert('RGBA').save(img/n,quality=88,method=6)
    return n
for lang,f in(('pt','pt-br/wiki-completa.html'),('en','en/full-wiki.html')):
    s=(src/f).read_text(encoding='utf8')
    sp=json.loads(re.search(r'window\.SP=(\{.*?\})',s,re.S).group(1))
    spn={k:save(base64.b64decode(v)) for k,v in sp.items()}
    need=sorted(set(re.findall(r'https://tr\.rbxcdn\.com/[^"\s]+',s))-set(urls))
    def get(u):
        for t in range(3):
            try:return u,save(urllib.request.urlopen(u,timeout=30).read())
            except Exception as e:err=e
        print('FALHOU',u,err);return u,None
    with cf.ThreadPoolExecutor(8) as ex:urls.update(ex.map(get,need))
    body=re.sub(r'<script.*?</script>',lambda m:m.group(0) if 'cout' in m.group(0) else '',s,flags=re.S)
    def inline(m):
        return ' src="../assets/img/%s"'%save(base64.b64decode(m.group(1)))
    body=re.sub(r' src="data:image/\w+;base64,([^"]+)"',inline,body)
    body=re.sub(r' data-k="(\w+)"',lambda m:' src="../assets/img/%s"'%spn[m.group(1)],body)
    body=re.sub(r'https://tr\.rbxcdn\.com/[^"\s]+',lambda m:'../assets/img/%s'%urls[m.group(0)] if urls[m.group(0)] else m.group(0),body)
    for m in re.finditer(r'<section id="(\w+)">(.*?)</section>',body,re.S):
        (root/f'content/{lang}/{m.group(1)}.html').write_text(m.group(2).strip()+'\n',encoding='utf8')
print(len(urls),'urls',sum(v is None for v in urls.values()),'falhas')
