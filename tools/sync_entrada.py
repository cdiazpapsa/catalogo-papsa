"""Regenera el índice de productos de la herramienta Entrada de Proyecto a partir de este repo.
Uso: python3 -I tools/sync_entrada.py /ruta/salida
Genera productos.json, proveedores.json e img/<prov>[-acabados].json (miniaturas JPEG 240 px).
Después: incrustar proveedores.json en index.html de la herramienta (constante PROVS) y republicar en el artifact
(ver tools/entrada.json) productos.json, img/*.json e index.html. Las entradas guardadas viven en la base del artifact y no se tocan."""
import re, json, base64, io, sys, html, os
from PIL import Image
from bs4 import BeautifulSoup
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT=R; OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/entrada-site'
os.makedirs(OUT+'/img',exist_ok=True)
s=re.sub(r'data:[^"\')]{200,}','DATAURI',open(f'{CAT}/index.html').read())
tiers={}
parts=re.split(r'<div class="tier-head tier-(\d)"[^>]*>',s)
for i in range(1,len(parts),2):
    for k,f in re.findall(r'data-prov-card="([^"]+)" onclick="location.href=\'([^\']+)\'',parts[i+1]):
        tiers[f.replace('-lp.html','').replace('.html','')]=int(parts[i])
def enc(uri, size=240):
    try:
        b=base64.b64decode(uri.split(',',1)[1]); im=Image.open(io.BytesIO(b))
        if im.mode in ('RGBA','LA','P'):
            im=im.convert('RGBA'); bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=im.split()[-1]); im=bg
        else: im=im.convert('RGB')
        im.thumbnail((size,size)); o=io.BytesIO(); im.save(o,'JPEG',quality=72,optimize=True)
        return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
    except Exception as e:
        return ''
provs=[]; prods=[]; total=0
for key,tier in tiers.items():
    for kind in ('','-acabados'):
        fn=f'{CAT}/{key}{kind}.html'
        if not os.path.exists(fn): continue
        raw=open(fn).read()
        m=re.search(r'<script id="imgdata" type="application/json">(.*?)</script>',raw,re.S)
        imgs=json.loads(m.group(1)) if m else []
        label=re.search(r'PROV_LABEL = "([^"]*)"',raw); label=json.loads('"'+label.group(1)+'"') if label else key
        soup=BeautifulSoup(re.sub(r'<script id="imgdata".*?</script>','',raw,flags=re.S),'lxml')
        used={}; out=[]
        for card in soup.select('.card'):
            sec=card.find_parent(class_='section')
            st=sec.select_one('.section-title').get_text(strip=True) if sec else ''
            im=card.select_one('img[data-i]')
            idx=int(im['data-i']) if im else -1
            if idx>=0 and idx<len(imgs):
                if idx not in used: used[idx]=len(used)
                ni=used[idx]
            else: ni=-1
            cl=card.select_one('.clave'); 
            for b in cl.select('button') if cl else []: b.decompose()
            r={'p':key,'s':st,'c':cl.get_text(strip=True) if cl else '',
               'n':(card.select_one('.nombre').get_text(strip=True) if card.select_one('.nombre') else ''),
               'd':(card.select_one('.dims').get_text(' ',strip=True) if card.select_one('.dims') else ''),
               'i':ni}
            if kind: r['a']=1
            if card.get('data-pdf'): r['pdf']=card['data-pdf']
            out.append(r)
        if not out: continue
        arr=['']*len(used)
        for old,new in used.items(): arr[new]=enc(imgs[old])
        name=f'{key}{kind}'
        with open(f'{OUT}/img/{name}.json','w') as f:
            f.write('[\n'+',\n'.join(json.dumps(a) for a in arr)+'\n]')
        total+=os.path.getsize(f'{OUT}/img/{name}.json')
        prods+=out
        if not kind: provs.append({'k':key,'l':label,'t':tier,'n':len(out)})
        print(name,len(out),len(arr),os.path.getsize(f'{OUT}/img/{name}.json')//1024,'KB',file=sys.stderr)
for pv in provs: pv['acab']=any(p.get('a') and p['p']==pv['k'] for p in prods)
with open(f'{OUT}/productos.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(p,ensure_ascii=False) for p in prods)+'\n]')
json.dump(provs,open(f'{OUT}/proveedores.json','w'),ensure_ascii=False,indent=0)
print('total img MB',total/1e6,'prods',len(prods),'json KB',os.path.getsize(f'{OUT}/productos.json')//1024,file=sys.stderr)
