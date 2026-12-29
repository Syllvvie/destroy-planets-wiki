"""Gera previa/ com as imagens embutidas, para mostrar o site antes de publicar."""
import re,base64,shutil,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;S=R/'site';O=R/'previa'
if O.exists():shutil.rmtree(O)
emb=lambda s:re.sub(r'\.\./assets/img/([\w.]+)',lambda m:'data:image/webp;base64,'+base64.b64encode((S/'assets/img'/m[1]).read_bytes()).decode(),re.sub(r'\.(js|css)\?v=\w+',r'.\1',s))
for l in('pt','en'):
    (O/l).mkdir(parents=True)
    shutil.copy(S/l/'indice.js',O/l/'indice.js')
    for f in (S/l).glob('*.html'):(O/l/f.name).write_text(emb(f.read_text(encoding='utf8')),encoding='utf8')
for f in('classico.css','wiki.js'):
    (O/'assets'/f).parent.mkdir(parents=True,exist_ok=True);shutil.copy(S/'assets'/f,O/'assets'/f)
h=(O/'pt/index.html').read_text(encoding='utf8').replace('"../','"')
h=re.sub(r'(href="|", ")([a-z-]+\.html)',r'\1pt/\2',h).replace('</title>','</title><meta name="claude:search" content="Prévia da wiki oficial de Destroy Planets for Powers, em português e inglês, com tabelas de poderes, planetas, bosses e códigos do jogo de Roblox, busca e filtros. Visual de wiki antiga, com fundo azul listrado e abas.">')
h=h.replace('src="indice.js"','src="indice-inicio.js"')
(O/'indice-inicio.js').write_text(re.sub(r'"([a-z-]+\.html)',r'"pt/\1',(S/'pt/indice.js').read_text(encoding='utf8')),encoding='utf8')
(O/'index.html').write_text(h,encoding='utf8')
