"""Мобильная читалка тома 3 «Безумие на двоих» — один самодостаточный HTML.

Использование: python3 build_html.py out/tom3_reader.html text/*.md
Разметка глав та же, что для build_docx.py.
"""
import html
import re
import sys

TITLE = "Безумие на двоих"
SUBTITLE = "Том 4"


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*([^*]+?)\*', r'<em>\1</em>', s)
    return s.replace('*', '')


def is_italic_para(l):
    return l.startswith('*') and l.endswith('*') and not l.startswith('**')


def convert(path):
    lines = [l.rstrip() for l in open(path, encoding='utf-8').read().split('\n')]
    paras = [l for l in lines]
    out, num, title = [], '', ''
    i = 0
    n = len(paras)
    def nxt(j):
        while j < n and not paras[j].strip():
            j += 1
        return j
    while i < n:
        l = paras[i].strip()
        if not l:
            i += 1; continue
        if l.startswith('# '):
            num = l[2:].strip(); i = nxt(i + 1)
            if i < n and paras[i].startswith('## '):
                title = paras[i][3:].strip(); i += 1
            continue
        if l.startswith('## '):
            # газетная вставка: рубрика [+ заголовок] + курсивные абзацы
            rubric = l[3:].strip().strip('*')
            j = nxt(i + 1)
            headline = ''
            if j < n and paras[j].startswith('## '):
                headline = paras[j][3:].strip(); j = nxt(j + 1)
            body = []
            while j < n and paras[j].strip() and is_italic_para(paras[j].strip()):
                body.append(paras[j].strip()[1:-1]); j = nxt(j + 1)
            h = '<aside class="news"><div class="news-rubric">' + inline(rubric) + '</div>'
            if headline:
                h += '<h3 class="news-head">' + inline(headline.strip('*')) + '</h3>'
            h += ''.join('<p>' + inline(b) + '</p>' for b in body) + '</aside>'
            out.append(h); i = j; continue
        if l.startswith('#### '):
            label = l[5:].strip()
            j = nxt(i + 1)
            cls = 'letter' if 'Письмо' in label else 'system'
            body = []
            while j < n and paras[j].strip():
                s = paras[j].strip()
                if s.startswith('>'):
                    blk = []
                    while j < n and paras[j].startswith('>'):
                        blk.append(paras[j][1:].strip()); j += 1
                    body.append('<p class="right">' + '<br>'.join(inline(b) for b in blk) + '</p>')
                    j = nxt(j)
                    if cls == 'system':
                        break
                    continue
                if cls == 'letter' and is_italic_para(s):
                    body.append('<p>' + inline(s[1:-1]) + '</p>'); j = nxt(j + 1); continue
                break
            out.append('<aside class="%s"><div class="card-label">%s</div>%s</aside>' % (cls, inline(label.rstrip(':')), ''.join(body)))
            i = j; continue
        if l.startswith('>'):
            blk = []
            while i < n and paras[i].startswith('>'):
                blk.append(paras[i][1:].strip()); i += 1
            out.append('<p class="right">' + '<br>'.join(inline(b) for b in blk) + '</p>')
            continue
        if l == '***':
            out.append('<div class="break" aria-hidden="true">✦ ✦ ✦</div>'); i += 1; continue
        if is_italic_para(l):
            out.append('<p class="it">' + inline(l[1:-1]) + '</p>')
        else:
            out.append('<p>' + inline(l) + '</p>')
        i += 1
    return num, title, '\n'.join(out)


CSS = r"""
:root{
  --bg:#f4f1fa; --bg2:#ebe6f6; --text:#2a2740; --muted:#6c6890; --accent:#6a5bd6; --accent2:#3f86c9;
  --card:#ffffffb8; --line:#d6cfee; --glow:#8f7ff0; --sel:#d9d1fb;
  --fs:18px; --lh:1.7; --font:'Literata','PT Serif',Georgia,serif;
}
:root[data-theme="dark"]{
  --bg:#15142a; --bg2:#1c1a36; --text:#d8d4ec; --muted:#9590b8; --accent:#a99bff; --accent2:#7fb4ee;
  --card:#211f3eb3; --line:#35315c; --glow:#7d6cf5; --sel:#3a3470;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#15142a; --bg2:#1c1a36; --text:#d8d4ec; --muted:#9590b8; --accent:#a99bff; --accent2:#7fb4ee;
    --card:#211f3eb3; --line:#35315c; --glow:#7d6cf5; --sel:#3a3470;
  }
}
:root[data-font="sans"]{ --font:'Nunito Sans','Segoe UI',Roboto,sans-serif; }
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font);font-size:var(--fs);line-height:var(--lh);
  background-image:radial-gradient(1200px 600px at 100% -10%, color-mix(in srgb,var(--accent2) 14%, transparent), transparent 60%),
                   radial-gradient(900px 500px at -10% 110%, color-mix(in srgb,var(--accent) 14%, transparent), transparent 60%);
  background-attachment:fixed; transition:background-color .3s,color .3s}
::selection{background:var(--sel)}
#progress{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));z-index:30}
header.bar{position:fixed;top:0;left:0;right:0;height:52px;display:flex;align-items:center;justify-content:space-between;
  padding:0 12px;background:color-mix(in srgb,var(--bg) 82%, transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line);z-index:20;transition:transform .25s}
header.bar.hide{transform:translateY(-100%)}
.bar-title{font-size:15px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0 8px;flex:1;text-align:center;font-family:var(--font)}
.icon{width:40px;height:40px;border:0;background:transparent;color:var(--accent);border-radius:12px;font-size:20px;cursor:pointer;display:grid;place-items:center}
.icon:active{background:var(--bg2)}
main{max-width:680px;margin:0 auto;padding:72px 20px 40px}
.cover{min-height:88vh;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.cover .orn{color:var(--accent);letter-spacing:.6em;opacity:.8}
.cover h1{font-size:2.3em;line-height:1.15;margin:.4em 0 .1em;font-weight:600;
  background:linear-gradient(120deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.cover .vol{font-size:1.1em;color:var(--muted);letter-spacing:.3em;text-transform:uppercase}
.cover .chs{margin-top:2.2em;color:var(--muted);font-size:.85em}
.btn{display:inline-block;margin-top:1.6em;padding:.7em 1.6em;border-radius:999px;border:1px solid var(--accent);color:var(--accent);
  background:transparent;font:inherit;font-size:.9em;cursor:pointer;text-decoration:none}
.btn.fill{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff;border-color:transparent}
section.chapter{padding-top:12px;scroll-margin-top:60px}
.ch-head{text-align:center;margin:0 0 2.2em;padding:14vh 0 .6em;position:relative}
.ch-head::before{content:"";position:absolute;left:50%;top:calc(14vh - 46px);width:300px;height:230px;transform:translateX(-50%);
  background:radial-gradient(closest-side,color-mix(in srgb,var(--glow) 20%,transparent),transparent);pointer-events:none}
.lotus{width:132px;height:72px;display:block;margin:0 auto .8em;position:relative;
  filter:drop-shadow(0 6px 16px color-mix(in srgb,var(--glow) 40%,transparent))}
.lotus .p1{fill:url(#lg);opacity:.22}
.lotus .p2{fill:url(#lg);opacity:.42}
.lotus .p3{fill:url(#lg);opacity:.9}
.lotus .ln{fill:none;stroke:var(--accent);stroke-width:.9;opacity:.55}
.lotus .w{fill:none;stroke:var(--accent2);stroke-width:1.1;stroke-linecap:round;opacity:.45}
.lotus .dot{fill:var(--accent2);opacity:.7}
.ch-num{font-size:.7em;letter-spacing:.7em;text-transform:uppercase;color:var(--accent2);padding-left:.7em;position:relative}
.ch-big{font-size:3.6em;line-height:1;margin:.08em 0 .12em;font-weight:400;position:relative;font-variant-numeric:lining-nums;
  background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.ch-title{font-size:1.55em;line-height:1.25;margin:.1em 0 .1em;font-weight:600;color:var(--accent);font-style:italic;position:relative}
.divider{width:230px;max-width:80%;height:22px;display:block;margin:.7em auto 0;position:relative}
.divider .l{stroke:url(#lgf);stroke-width:1}
.divider .lr{stroke:url(#lgfr);stroke-width:1}
.divider .b{fill:url(#lg)}
.divider .d{fill:var(--accent2);opacity:.6}
.ch-end{display:block;width:54px;height:30px;margin:2.4em auto .2em;opacity:.8}
p{margin:0 0 .9em;text-indent:1.4em;text-align:justify;hyphens:auto;-webkit-hyphens:auto}
.ch-head + p{text-indent:0}
.ch-head + p::first-letter{float:left;font-size:3.1em;line-height:.9;padding:.06em .1em 0 0;color:var(--accent);font-weight:600}
p.it{font-style:italic}
p.right{text-align:right;text-indent:0;font-style:italic}
.break{text-align:center;color:var(--accent);opacity:.7;letter-spacing:.4em;margin:1.6em 0;font-size:.9em}
aside{margin:1.4em 0;padding:1em 1.1em;border-radius:16px;border:1px solid var(--line);background:var(--card)}
aside p{text-indent:0;margin:.3em 0}
aside.system{border-color:color-mix(in srgb,var(--glow) 55%, var(--line));
  box-shadow:0 0 0 1px color-mix(in srgb,var(--glow) 18%, transparent),0 6px 26px -10px var(--glow);
  font-family:'Nunito Sans','Segoe UI',Roboto,sans-serif;font-size:.88em}
aside.system p,aside.system p.right{text-align:left;font-style:italic}
.card-label{font-size:.72em;letter-spacing:.25em;text-transform:uppercase;color:var(--accent2);margin-bottom:.4em;font-style:normal;font-family:'Nunito Sans','Segoe UI',Roboto,sans-serif}
aside.letter{font-style:italic;background:color-mix(in srgb,var(--card) 70%, var(--bg2))}
aside.letter p.right{text-align:right}
aside.news{border-style:double;border-width:3px;border-color:var(--line)}
.news-rubric{font-size:.75em;letter-spacing:.2em;text-transform:uppercase;color:var(--accent);text-align:center;font-family:'Nunito Sans','Segoe UI',Roboto,sans-serif}
.news-head{text-align:center;font-size:1.1em;line-height:1.3;margin:.4em 0 .7em}
aside.news p{font-style:italic;font-size:.95em;text-align:justify}
.ch-nav{display:flex;gap:10px;justify-content:space-between;margin:2.4em 0 1em}
.ch-nav a{flex:1;text-align:center;padding:.65em .4em;border-radius:14px;border:1px solid var(--line);color:var(--accent);text-decoration:none;font-size:.8em;background:var(--card)}
.ch-nav a.empty{visibility:hidden}
.drawer{position:fixed;inset:0;z-index:40;display:none}
.drawer.open{display:block}
.drawer .shade{position:absolute;inset:0;background:#0007}
.panel{position:absolute;top:0;bottom:0;width:min(88vw,380px);background:var(--bg);border-right:1px solid var(--line);padding:18px 16px;overflow:auto;
  font-family:'Nunito Sans','Segoe UI',Roboto,sans-serif}
.panel.right{right:0;border-right:0;border-left:1px solid var(--line)}
.panel h2{font-size:14px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);margin:6px 0 12px;font-weight:600}
.toc a{display:block;padding:10px 12px;border-radius:12px;color:var(--text);text-decoration:none;font-size:15px;line-height:1.35}
.toc a small{display:block;color:var(--accent2);font-size:11px;letter-spacing:.2em;text-transform:uppercase}
.toc a.cur{background:var(--bg2);color:var(--accent)}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:14px 0;font-size:15px}
.seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.seg button{border:0;background:transparent;color:var(--text);padding:8px 12px;font:inherit;font-size:14px;cursor:pointer}
.seg button.on{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff}
.end{text-align:center;color:var(--muted);margin:3em 0 2em}
@media (min-width:700px){ main{padding-top:84px} }
@media (max-width:560px){ p{text-align:left} aside.news p{text-align:left} }
"""

JS = r"""
(function(){
const root=document.documentElement, KEY='bnd4-reader';
let st={theme:null,fs:18,lh:1.7,font:'serif',pos:0};
try{Object.assign(st,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
if(st.theme==='night')st.theme='dark'; if(st.theme==='day')st.theme='light';
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
function apply(){
  if(st.theme) root.dataset.theme=st.theme; else delete root.dataset.theme;
  root.style.setProperty('--fs',st.fs+'px'); root.style.setProperty('--lh',st.lh);
  root.dataset.font=st.font;
  document.querySelectorAll('[data-set]').forEach(b=>{const [k,v]=b.dataset.set.split(':');b.classList.toggle('on',String(st[k])===v||(k==='theme'&&!st.theme&&v==='auto'))});
  document.getElementById('fsv').textContent=st.fs;
}
document.querySelectorAll('[data-set]').forEach(b=>b.addEventListener('click',()=>{const [k,v]=b.dataset.set.split(':');
  if(k==='theme') st.theme=(v==='auto'?null:v); else if(k==='lh') st.lh=parseFloat(v); else st[k]=v; apply(); save();}));
document.getElementById('fsm').onclick=()=>{st.fs=Math.max(14,st.fs-1);apply();save()};
document.getElementById('fsp').onclick=()=>{st.fs=Math.min(26,st.fs+1);apply();save()};
const drawers={toc:document.getElementById('toc'),set:document.getElementById('set')};
function openD(k){drawers[k].classList.add('open')} function closeD(){Object.values(drawers).forEach(d=>d.classList.remove('open'))}
document.getElementById('btoc').onclick=()=>openD('toc'); document.getElementById('bset').onclick=()=>openD('set');
document.querySelectorAll('.shade,.toc a').forEach(e=>e.addEventListener('click',closeD));
const bar=document.querySelector('header.bar'), prog=document.getElementById('progress'), ttl=document.querySelector('.bar-title');
const chs=[...document.querySelectorAll('section.chapter')], links=[...document.querySelectorAll('.toc a')];
let lastY=scrollY, ticking=false;
function onScroll(){
  const y=scrollY, h=document.documentElement.scrollHeight-innerHeight;
  prog.style.width=(h>0?y/h*100:0)+'%';
  bar.classList.toggle('hide', y>lastY && y>200); lastY=y;
  let cur=null; for(const c of chs){ if(c.offsetTop-120<=y) cur=c; }
  ttl.textContent=cur?cur.dataset.label:'Безумие на двоих · Том 4';
  links.forEach(a=>a.classList.toggle('cur',cur&&a.getAttribute('href')==='#'+cur.id));
  st.pos=y; ticking=false;
}
addEventListener('scroll',()=>{if(!ticking){requestAnimationFrame(onScroll);ticking=true}},{passive:true});
document.querySelector('main').addEventListener('click',e=>{if(e.target.closest('a,button'))return;if(getSelection().toString())return;bar.classList.toggle('hide');});
setInterval(save,3000); addEventListener('pagehide',save);
apply();
const cont=document.getElementById('cont');
if(st.pos>400){cont.style.display='inline-block';cont.onclick=e=>{e.preventDefault();scrollTo(0,st.pos)};}
onScroll();
})();
"""


LOTUS = '''<svg class="lotus" viewBox="0 0 132 72" aria-hidden="true"><path class="p1" d="M66 56 C50 49 30 46 12 49 C24 58 46 61 66 56 Z"/><path class="p1" d="M66 56 C82 49 102 46 120 49 C108 58 86 61 66 56 Z"/><path class="p2" d="M66 56 C57 41 43 31 29 28 C33 43 47 54 66 56 Z"/><path class="p2" d="M66 56 C75 41 89 31 103 28 C99 43 85 54 66 56 Z"/><path class="p3" d="M66 6 C77 21 77 42 66 56 C55 42 55 21 66 6 Z"/><path class="ln" d="M66 14 C70 25 70 42 66 52 M66 14 C62 25 62 42 66 52"/><path class="w" d="M20 64 Q33 60 46 64 T72 64 T98 64 T118 64"/><circle class="dot" cx="66" cy="70" r="1.4"/></svg>'''
DIV = '''<svg class="divider" viewBox="0 0 230 22" aria-hidden="true"><line class="l" x1="8" y1="14" x2="96" y2="14"/><line class="lr" x1="134" y1="14" x2="222" y2="14"/><circle class="d" cx="100" cy="14" r="1.6"/><circle class="d" cx="130" cy="14" r="1.6"/><path class="b" d="M115 2 C120 8 120 14 115 19 C110 14 110 8 115 2 Z"/><path class="b" style="opacity:.5" d="M115 19 C109 17 105 13 103 10 C108 11 112 14 115 19 Z"/><path class="b" style="opacity:.5" d="M115 19 C121 17 125 13 127 10 C122 11 118 14 115 19 Z"/></svg>'''
ENDM = '''<svg class="ch-end" viewBox="0 0 54 30" aria-hidden="true"><path fill="url(#lg)" opacity=".35" d="M27 24 C20 21 11 20 4 21 C9 26 19 27 27 24 Z"/><path fill="url(#lg)" opacity=".35" d="M27 24 C34 21 43 20 50 21 C45 26 35 27 27 24 Z"/><path fill="url(#lg)" opacity=".6" d="M27 24 C23 17 17 13 11 12 C13 19 19 23 27 24 Z"/><path fill="url(#lg)" opacity=".6" d="M27 24 C31 17 37 13 43 12 C41 19 35 23 27 24 Z"/><path fill="url(#lg)" d="M27 2 C32 9 32 18 27 24 C22 18 22 9 27 2 Z"/></svg>'''


def build(out, files):
    chapters = [convert(f) for f in files]
    toc = []
    body = []
    ids = ['ch' + re.sub(r'\D', '', c[0]) for c in chapters]
    for k, (num, title, h) in enumerate(chapters):
        cid = ids[k]
        toc.append('<a href="#%s"><small>%s</small>%s</a>' % (cid, html.escape(num), html.escape(title)))
        prev = '<a href="#%s">← %s</a>' % (ids[k - 1], html.escape(chapters[k - 1][0])) if k else '<a class="empty">.</a>'
        nxt = '<a href="#%s">%s →</a>' % (ids[k + 1], html.escape(chapters[k + 1][0])) if k + 1 < len(chapters) else '<a href="#top">К началу ↑</a>'
        tpl = ('<section class="chapter" id="%s" data-label="%s">'
               '<div class="ch-head">' + LOTUS + '<div class="ch-num">Глава</div><div class="ch-big">%s</div><h2 class="ch-title">%s</h2>' + DIV + '</div>%s'
               + ENDM + '<nav class="ch-nav">%s%s</nav></section>')
        body.append(tpl % (cid, html.escape(num + '. ' + title), html.escape(re.sub(r'\D', '', num)), html.escape(title), h, prev, nxt))
    first, last = chapters[0][0], chapters[-1][0]
    rng = re.sub(r'\D', '', first) + '–' + re.sub(r'\D', '', last)
    doc = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#15142a" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f4f1fa" media="(prefers-color-scheme: light)">
<title>{TITLE}, том 4</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&family=Nunito+Sans:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>{CSS}</style></head>
<body id="top">
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--accent)"/><stop offset="1" style="stop-color:var(--accent2)"/></linearGradient><linearGradient id="lgf" gradientUnits="userSpaceOnUse" x1="8" y1="0" x2="96" y2="0"><stop offset="0" style="stop-color:var(--accent);stop-opacity:0"/><stop offset="1" style="stop-color:var(--accent);stop-opacity:.8"/></linearGradient><linearGradient id="lgfr" gradientUnits="userSpaceOnUse" x1="134" y1="0" x2="222" y2="0"><stop offset="0" style="stop-color:var(--accent2);stop-opacity:.8"/><stop offset="1" style="stop-color:var(--accent2);stop-opacity:0"/></linearGradient></defs></svg>
<div id="progress"></div>
<header class="bar"><button class="icon" id="btoc" aria-label="Оглавление">☰</button><div class="bar-title">{TITLE} · {SUBTITLE}</div><button class="icon" id="bset" aria-label="Настройки">Aa</button></header>
<main>
<div class="cover">{LOTUS}<h1>{TITLE}</h1><div class="vol">{SUBTITLE}</div>
<div class="chs">Главы {rng}</div>
<a class="btn fill" href="#{ids[0]}">Начать читать</a><a class="btn" id="cont" href="#" style="display:none">Продолжить с места</a></div>
{''.join(body)}
<div class="end">✦ ✦ ✦<br>Конец четвертого тома</div>
</main>
<div class="drawer" id="toc"><div class="shade"></div><div class="panel"><h2>Оглавление</h2><div class="toc">{''.join(toc)}</div></div></div>
<div class="drawer" id="set"><div class="shade"></div><div class="panel right"><h2>Настройки</h2>
<div class="row">Тема<div class="seg"><button data-set="theme:auto">Авто</button><button data-set="theme:light">День</button><button data-set="theme:dark">Ночь</button></div></div>
<div class="row">Размер<div class="seg"><button id="fsm">A−</button><button disabled id="fsv">18</button><button id="fsp">A+</button></div></div>
<div class="row">Интервал<div class="seg"><button data-set="lh:1.5">1,5</button><button data-set="lh:1.7">1,7</button><button data-set="lh:1.9">1,9</button></div></div>
<div class="row">Шрифт<div class="seg"><button data-set="font:serif">С засечками</button><button data-set="font:sans">Без</button></div></div>
</div></div>
<script>{JS}</script>
</body></html>"""
    open(out, 'w', encoding='utf-8').write(doc)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2:])
