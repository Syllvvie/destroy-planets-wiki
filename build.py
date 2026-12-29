"""Monta o site em site/. Uso: python build.py [--tema espacial]"""
import hashlib,re,sys,json,html,shutil,pathlib
R=pathlib.Path(__file__).resolve().parent;OUT=R/'site'
TEMA='espacial' if 'espacial' in sys.argv else 'classico'
SITE='https://syllvvie.github.io/destroy-planets-wiki/'
REPO='https://github.com/Syllvvie/destroy-planets-wiki'
P=[('guia','index','Começo','Start here'),('faq','perguntas','Perguntas frequentes','FAQ'),('tier','tier-lists','Tier lists','Tier lists'),('ferramentas','ferramentas','Ferramentas','Tools'),('poderes','poderes','Poderes','Powers'),('traits','traits','Traits','Traits'),('bosses','bosses','Bosses','Bosses'),('eventos','eventos','Eventos e códigos','Events and codes'),('equip','equipamento','Equipamento e upgrades','Gear and upgrades'),('progresso','treino','Treino e rebirth','Training and rebirth'),('conquistas','conquistas','Conquistas e quests','Achievements and quests'),('planetas','planetas','Planetas e Reactor','Planets and Reactor'),('loja','loja','Loja','Shop'),('sufixos','sufixos','Sufixos','Suffixes'),('novidades','novidades','Novidades','What\'s new')]
COR={'#c02000':'#ff7a6b','#8a7400':'#ffd84a','#1f7a1f':'#79e079','#007f86':'#55dde2','#c4105a':'#ff7db5','#b36b00':'#ffb04a','#7a20c0':'#c99aff','#0060c0':'#7ab8ff'}
RAR=[('Transcendent','#c02000'),('Divine','#8a7400'),('Planetary','#1f7a1f'),('Celestial','#007f86'),('Mythic','#c4105a'),('Legendary','#b36b00'),('Epic','#7a20c0'),('Rare','#0060c0')]
T={'pt':dict(lang='pt-BR',of='Wiki oficial',tit='Destroy Planets for Powers Wiki',up='Voltar ao topo',menu='Páginas',erro='Reportar erro',rod='Wiki oficial, criada por 0sylv1e. O jogo e suas imagens pertencem à Busted Bricks Studios. Os valores podem mudar a cada atualização.',at='Dados de 02/01/2027.',ok='Entendi',q='Ainda não confirmado',
 h='Do Mercury ao fim do universo',sub='Poderes, planetas, bosses e códigos do jogo, em tabelas para comparar.',bus='Buscar poder, planeta, trait, boss…',go='Buscar',nada='Nada encontrado. Tente o nome em inglês, como aparece no jogo.',pag='Páginas da wiki',com='Por onde começar',cod='Códigos',codl='Ver todos os códigos',raid='Próximos eventos',ev='Evento',em='Começa em',**{'as':'Horário (no seu relógio)'},agora='Agora! Acaba em',vida='Planetas da primeira galáxia e a vida de cada um',
 f='Filtrar por nome ou como pegar',n='# poderes',z='Nenhum poder combina com esses filtros. Desmarque uma raridade ou limpe a busca.',
 dano='Dano teórico: calculado com o dano e a recarga de cada golpe.'),
'en':dict(lang='en',of='Official Wiki',tit='Destroy Planets for Powers Wiki',up='Back to top',menu='Pages',erro='Report an error',rod='Official wiki, created by 0sylv1e. The game and its images belong to Busted Bricks Studios. Values can change with any update.',at='Data from January 2, 2027.',ok='Got it',q='Not confirmed yet',
 h='From Mercury to the end of the universe',sub='Powers, planets, bosses and codes, in tables you can compare.',bus='Search a power, planet, trait, boss…',go='Search',nada='Nothing found. Try the name exactly as it appears in the game.',pag='Wiki pages',com='Where to start',cod='Codes',codl='See all codes',raid='Next events',ev='Event',em='Starts in',**{'as':'Time (on your clock)'},agora='Live now! Ends in',vida='Planets of the first galaxy and the health of each one',
 f='Filter by name or how to get it',n='# powers',z='No power matches these filters. Clear a rarity or the search box.',
 dano='Theoretical damage: worked out from each move\'s damage and cooldown.')}
def social(tit,sub,cam):return f'<meta property="og:type" content="website"><meta property="og:site_name" content="Destroy Planets for Powers Wiki"><meta property="og:title" content="{tit}"><meta property="og:description" content="{sub}"><meta property="og:url" content="{SITE}{cam}"><meta property="og:image" content="{SITE}assets/capa.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#2a5a9c">'
# versão no endereço: quando o arquivo muda, o navegador baixa o novo na hora
def ver(x):return '?v='+hashlib.sha1(x).hexdigest()[:8]
def duv(t,k):return f'<button type="button" class="duvida" aria-label="{t["q"]}" data-t="{html.escape(t[k])}">?</button>'
def ler(l,s):return (R/f'content/{l}/{s}.html').read_text(encoding='utf8')
def slug(n):return 'poder-'+re.sub('[^a-z0-9]+','-',n.lower()).strip('-')
def plano(x):return html.unescape(re.sub('<[^>]+>','',x)).strip()
def links(s):
    for a,b,*_ in P:s=s.replace(f'href="#{a}"',f'href="{b}.html"')
    return s
# eventos com hora fixa: nome pt, nome en, minuto do primeiro começo, duração fixa em segundos (0 = varia)
EVENTOS=[('Planet Raid','Planet Raid',0,0),('Snow Blast','Snow Blast',15,120),('Árvore de Natal / Krampus','Christmas Tree / Krampus',22,300)]
def agenda(t):
    i=0 if t['lang']=='pt-BR' else 1
    l=''.join(f'<tr data-min="{e[2]}" data-dura="{e[3]}"><td>{e[i]}</td><td><b class="falta"></b></td><td class="hora"></td></tr>' for e in EVENTOS)
    return f'<h3>{t["raid"]}</h3><div class="scroll"><table class="agenda" data-agora="{t["agora"]}"><thead><tr><th>{t["ev"]}</th><th>{t["em"]}</th><th>{t["as"]}</th></tr></thead><tbody>{l}</tbody></table></div>'
# destaque do evento na página inicial; o wiki.js esconde a caixa quando a data de fim passa
FIM_EVENTO=1799157600
def destaque(l):
    pt=l=='pt';tab=ler(l,'poderes').split('</table>')[0]
    def lado(nome,poder):
        img=re.search(r'src="([^"]+)"[^>]*>'+poder,tab)[1]
        return f'<a href="poderes.html#{slug(poder)}"><img src="{img}" width="64" height="64" alt=""><span><b>{nome}</b>{poder}</span></a>'
    tx=dict(h='Evento: Storm vs Dread',f='Acaba em ',z='Evento encerrado.',p='Escolha um lado, junte 10.000 pontos e ganhe o poder.',a='Ver missões e prêmios') if pt else dict(h='Event: Storm vs Dread',f='Ends in ',z='Event over.',p='Pick a side, collect 10,000 points and the power is yours.',a='See quests and prizes')
    return f'''<div class="evento"><h3>{tx['h']}</h3><div class="caixa"><div class="lados">{lado('Storm','Thunderhorn')}<i>VS</i>{lado('Dread','Dread Regent')}</div><div><p><b class="ate" data-fim="{FIM_EVENTO}" data-f="{tx['f']}" data-z="{tx['z']}"></b></p><p>{tx['p']}</p><p><a href="eventos.html#storm-vs-dread">{tx['a']}</a></p></div></div></div>'''
# próximo evento do quadro do jogo: começa 02/01/2027 às 14:00 UTC; a caixa some sozinha quando a hora chega
INICIO_PROXIMO=1798898400
def proximo(l):
    tx=dict(h='Próximo evento: MUI Goku + AA',f='Começa em ',p='Sábado, 2 de janeiro, às 11:00 (Brasília).') if l=='pt' else dict(h='Next event: MUI Goku + AA',f='Starts in ',p='Saturday, January 2, at 14:00 UTC.')
    return f'''<div class="evento"><h3>{tx['h']}</h3><div class="caixa"><div><p><b class="ate" data-fim="{INICIO_PROXIMO}" data-f="{tx['f']}" data-z=""></b></p><p>{tx['p']}</p></div></div></div>'''
# caixa do evento de inverno: sem data de fim, porque o jogo não mostra uma
def inverno(l):
    pt=l=='pt';tab=ler(l,'poderes').split('</table>')[0]
    pr=dict(re.findall(r'<tr><td>([^<]+)</td><td>([^<]+)</td></tr>',re.sub(r'<img[^>]*>','',re.search(r'<h3[^>]*>[^<]*\(Snowflakes\)</h3>.*?</table>',ler(l,'loja'),re.S)[0])))
    def item(p):
        img=re.search(r'src="([^"]+)"[^>]*>'+p+'</td>',tab)[1]
        return f'<a href="poderes.html#{slug(p)}"><img src="{img}" width="64" height="64" alt=""><span><b>{p}</b>{pr[p]} Snowflakes</span></a>'
    tx=dict(h='Evento de Inverno',f='Próximo Snow Blast em ',z='Snow Blast acontecendo agora!',p='Junte Snowflakes no Snow Blast e na Árvore de Natal e troque na Loja de Inverno.',a='Como farmar Snowflakes',b='Ver a loja') if pt else dict(h='Winter Event',f='Next Snow Blast in ',z='Snow Blast is on right now!',p='Collect Snowflakes in Snow Blast and at the Christmas Tree, then spend them in the Winter Shop.',a='How to farm Snowflakes',b='See the shop')
    return f'''<div class="evento"><h3>{tx['h']}</h3><div class="caixa"><div class="lados">{item('Krampus')}{item('Krampus Scythe')}</div><div><p><b class="ciclo" data-min="15" data-dura="120" data-f="{tx['f']}" data-z="{tx['z']}"></b></p><p>{tx['p']}</p><p><a href="eventos.html#snowflakes">{tx['a']}</a> | <a href="loja.html#inverno">{tx['b']}</a></p></div></div></div>'''
# última entrada da página de novidades
def ultima(l):
    m=re.search(r'<h3>(.*?)</h3>',ler(l,'novidades'))[1]
    return f'<h3>{"Novidades" if l=="pt" else "What&#x27;s new"}</h3><p>{m}. <a href="novidades.html">{"Ver o que mudou" if l=="pt" else "See what changed"}</a></p>'
def marcar(a,s,t):
    def h(rx,k):
        nonlocal s
        s,n=re.subn(rx,lambda m:m[1]+duv(t,k)+m[2],s);assert n,(a,rx)
    if a=='tier':
        s=re.sub(r'<span class="chip">(<img[^>]*>)([^<]+?)( ?<)',lambda m:f'<span class="chip">{m[1]}<a href="poderes.html#{slug(m[2])}">{m[2]}</a>{m[3]}' if m[2] in NOMES else m[0],s)
    if a=='ferramentas':h(r'(<h3[^>]*>[^<]*)(</h3>)','dano')
    if a=='eventos':s=s.replace('</h2>','</h2>'+agenda(t),1)
    return s
def poderes(s,t):
    c=s.index('<table>');s=s[:c]+'<table class="tpoder">'+s[c+7:]
    fim=s.index('</table>');tab=s[:fim]
    tab=re.sub(r'(<tr><td><img[^>]*>)([^<]+?)( <small>|</td>)',lambda m:f'{m[1]}<a class="ir" href="#{slug(m[2])}">{m[2]}</a>{m[3]}',tab)
    b=''.join(f'<button type="button" aria-pressed="false" data-r="{n}" style="--c:{c}">{n}</button>' for n,c in RAR)
    fil=f'<div class="filtros"><input type="search" aria-label="{t["f"]}" placeholder="{t["f"]}">{b}</div><p class="conta" aria-live="polite" data-n="{t["n"]}" data-z="{t["z"]}"></p>'
    tab=tab.replace('<div class="scroll">',fil+'<div class="scroll">',1)
    # fichas na mesma ordem da tabela (do mais forte ao mais fraco)
    resto=s[fim:];d=re.findall(r'<details class="pw.*?</details>',resto,re.S);i=resto.index(d[0]);j=resto.rindex(d[-1])+len(d[-1])
    d=[re.sub(r'<details class="pw',lambda m:'<details id="'+slug(re.search(r'<summary><img[^>]*>(.*?) <',x)[1])+'" class="pw',x,count=1) for x in d]
    fora=re.sub(r'<details class="pw.*?</details>','',resto[i:j],flags=re.S)
    return tab+resto[:i]+''.join(reversed(d))+fora+resto[j:]
def inicio(l,t):
    s=ler(l,'guia');pl=re.findall(r'<div class="pl[^>]*><img[^>]*src="([^"]+)"[^>]*><span>([^<]+)</span><small>([^<]+)',ler(l,'planetas'))[:6]
    tam=[44,62,84,116,150,196]
    sis=''.join(f'<li style="width:{w}px;min-width:min({w}px,8vw)"><a href="planetas.html"><img src="{a}" width="{w}" height="{w}" alt=""><span>{n}</span><small>{v}</small></a></li>' for (a,n,v),w in zip(pl,tam))
    ic=re.findall(r'<a class="card" href="#(\w+)">(.*?)<span>',s);nm={a:(b,pt if l=='pt' else en) for a,b,pt,en in P};ind=''
    for k,m in ic:
        g=re.search(r'src="([^"]+)"',m);ind+=f'<li><a href="{nm[k][0]}.html">'+(f'<img src="{g[1]}" alt="">' if g else '<i>Qa</i>')+f'{nm[k][1]}</a></li>'
    ol=re.search(r'<ol>.*?</ol>',s,re.S)[0]
    cods=re.findall(r'<tr><td>(<code>.*?</code>)</td><td>(.*?)</td>',ler(l,'eventos'))
    ct='<div class="scroll"><table><tbody>'+''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a,b in cods[-3:])+'</tbody></table></div>'
    topo=f'<h2>{nm["guia"][1]}</h2>' if TEMA=='classico' else ''
    return ultima(l)+topo+f'''<div class="abre"><ul class="sistema" aria-label="{t["vida"]}">{sis}</ul><h1>{t["h"]}</h1><p>{t["sub"]}</p></div>
{proximo(l)}
{destaque(l)}
{inverno(l)}
{agenda(t)}
<h3>{t["pag"]}</h3><ul class="indice">{ind}</ul>
<div class="duas"><div><h3>{t["com"]}</h3>{ol}</div><div><h3>{t["cod"]}</h3>{ct}<p><a href="eventos.html">{t["codl"]}</a></p></div></div>'''
def indice(l):
    o=[];v=set()
    for a,b,pt,en in P:
        if a in('guia','ferramentas','tier'):continue
        nome=pt if l=='pt' else en
        for tb in re.findall(r'<tbody>(.*?)</tbody>',ler(l,a),re.S):
            for r in re.findall(r'<tr><td>\d+\. [^<]*</td><td>(.*?)</td>' if a=='planetas' and '. Solar System<' in tb else r'<tr><td[^>]*>(.*?)</td>',tb,re.S):
                n=plano(re.sub('<small>.*?</small>','',r))
                if len(n)>2 and not re.match(r'^[\d~:.,x+ -]+\w{0,3}$',n) and (n,a) not in v:
                    v.add((n,a));ehp=a=='poderes' and f'>{n}</a>' in poderes(ler(l,a),T[l]).split('</table>')[0]
                    o.append([n,nome,b+'.html'+('#'+slug(n) if ehp else '')])
    return o
NOMES=set(re.findall(r'<tr><td><img[^>]*>([^<]+?)(?: <small>|</td>)',ler('pt','poderes').split('</table>')[0]))
def main():
    if OUT.exists():shutil.rmtree(OUT)
    shutil.copytree(R/'assets',OUT/'assets')
    for l,t in T.items():
        (OUT/l).mkdir();ot='en' if l=='pt' else 'pt';idx=json.dumps(indice(l),ensure_ascii=False)
        (OUT/l/'indice.js').write_text('window.INDICE='+idx,encoding='utf8');vi=ver(idx.encode());vc=ver((R/f'assets/{TEMA}.css').read_bytes());vj=ver((R/'assets/wiki.js').read_bytes())
        for a,b,pt,en in P:
            nome=pt if l=='pt' else en
            c=inicio(l,t) if a=='guia' else ler(l,a)
            if a=='poderes':c=poderes(c,t)
            c=links(marcar(a,c,t))
            if TEMA=='espacial':
                for k,v in COR.items():c=c.replace(k,v)
            nav=''.join(f'<a href="{y}.html"{" aria-current=page" if y==b else ""}>{(p if l=="pt" else e)}</a>' for _,y,p,e in P)
            li=''.join(f'<b>{x.upper()}</b>' if x==l else f'<a href="../{x}/{b}.html" data-lang="{x}" hreflang="{x}">{x.upper()}</a>' for x in('pt','en'))
            erro=f'{REPO}/issues/new?title='+html.escape(f'[{l}/{b}] ').replace(' ','%20')
            tit=t['tit'] if a=='guia' else f'{nome} - {t["tit"]}'
            js=f'<script src="indice.js{vi}"></script>'
            (OUT/l/f'{b}.html').write_text(f'''<!doctype html><html lang="{t["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{tit}</title><meta name="description" content="{t["sub"]}">{social(tit,t["sub"],f"{l}/{b}.html")}<link rel="alternate" hreflang="{ot}" href="../{ot}/{b}.html"><link rel="stylesheet" href="../assets/{TEMA}.css{vc}"></head><body><div id="box"><header><div class="topo"><a class="nome" href="index.html">{t["tit"]}</a><span class="oficial">{t["of"]}</span><div class="lingua">{li}</div></div><nav aria-label="{t["menu"]}">{nav}</nav></header><form class="busca" role="search"><input type="search" aria-label="{t["bus"]}" placeholder="{t["bus"]}"><button>{t["go"]}</button></form><ul id="achados" aria-live="polite" data-z="{t["nada"]}" hidden></ul><main>{c}</main><footer><p>{t["rod"]}</p><p>{t["at"]} <a href="{erro}">{t["erro"]}</a></p></footer></div><dialog id="aviso"><p></p><button type="button">{t["ok"]}</button></dialog><button type="button" id="topo" title="{t["up"]}" aria-label="{t["up"]}" hidden>▲</button>{js}<script src="../assets/wiki.js{vj}"></script></body></html>''',encoding='utf8')
    (OUT/'.nojekyll').touch()
    (OUT/'index.html').write_text('''<!doctype html><meta charset="utf-8"><title>Destroy Planets for Powers Wiki</title>'''+social(T['en']['tit'],T['en']['sub'],'')+'''<script>let l;try{l=localStorage.lang}catch{}location.replace((l||(navigator.language.startsWith('pt')?'pt':'en'))+'/index.html')</script><a href="pt/index.html">Português</a> <a href="en/index.html">English</a>''',encoding='utf8')
    (OUT/'404.html').write_text(f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Destroy Planets for Powers Wiki</title><link rel="stylesheet" href="{SITE}assets/{TEMA}.css"><div id="box"><main><h2>Page not found / Página não encontrada</h2><p><a href="{SITE}en/index.html">Open the wiki</a> | <a href="{SITE}pt/index.html">Abrir a wiki</a></p></main></div>',encoding='utf8')
    print('ok',TEMA)
main()
