"""Build the offline analysis reader and image library. No third-party dependencies beyond Pillow."""
from pathlib import Path
from collections import Counter
from urllib.parse import quote, unquote, urlparse
from html import escape
from html.parser import HTMLParser
from PIL import Image, ImageOps
import json, re, os, concurrent.futures, time

OUT = Path(__file__).resolve().parent
manifest = json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
SOURCE_ROOT_TEXT = manifest.get('source_root', '../../references/images')
if Path(SOURCE_ROOT_TEXT).is_absolute() or re.match(r'^[A-Za-z]:', SOURCE_ROOT_TEXT):
    raise ValueError('manifest.source_root must be relative to the study directory')
ROOT = (OUT/SOURCE_ROOT_TEXT).resolve()
images = manifest['images']
hash_counts = Counter(r['sha256'] for r in images)
reports = [
 ('overview','The full picture','Collection-wide findings','READ-ME-ANALYSIS.md'),
 ('fashion','Fashion, winter & sport','171 images · 5 folders','fashion-winter-sport-analysis.md'),
 ('culture','Culture & emotion','107 images · 8 folders','culture-concept-analysis.md'),
 ('products','Product advertising','129 images · 9 folders','product-analysis.md'),
 ('flyer','Conceptual posters','166 images · 1 folder','flyer-analysis.md'),
]

def original_path(record):
    relative=Path(record['relative_path'])
    if relative.is_absolute() or re.match(r'^[A-Za-z]:', str(relative)):
        raise ValueError(f"Image path must be relative: {record['id']}")
    resolved=(ROOT/relative).resolve()
    resolved.relative_to(ROOT)
    return resolved

def relative_url(target):
    target=str(target).strip().strip('<>')
    if target.startswith(('http://','https://','mailto:','#','data:')): return target
    path_text=unquote(target).replace('file:///','').replace('\\','/')
    if Path(path_text).is_absolute():
        path=Path(path_text)
        return quote(os.path.relpath(path,OUT).replace('\\','/'),safe='/')
    if re.match(r'^[A-Za-z]:/',path_text):
        raise ValueError('Unexpected machine-specific Windows path')
    return quote(path_text,safe='/')

def plain_inline(text):
    text=escape(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',text)
    text=re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)',r'<em>\1</em>',text)
    return text

def inline(text):
    pattern=r'(`[^`]+`|!?\[[^\]]+\]\((?:<[^>]+>|[^)]+)\))'
    parts=re.split(pattern,text)
    output=[]
    for part in parts:
        if part.startswith('`') and part.endswith('`'):
            output.append('<code>'+escape(part[1:-1])+'</code>')
        elif re.match(r'!?\[',part):
            m=re.fullmatch(r'(!?)\[([^\]]+)\]\((<[^>]+>|[^)]+)\)',part)
            if not m: output.append(plain_inline(part));continue
            image,label,target=m.groups()
            href=escape(relative_url(target),quote=True)
            if image: output.append(f'<img src="{href}" alt="{escape(label,quote=True)}" loading="lazy">')
            else:
                external=' target="_blank" rel="noopener noreferrer"' if target.startswith(('http://','https://')) else ''
                output.append(f'<a href="{href}"{external}>{plain_inline(label)}</a>')
        else: output.append(plain_inline(part))
    return ''.join(output)

def markdown(text,report_id):
    """Render the report subset: headings, prose, lists, fenced code, blockquotes and GFM tables."""
    lines=text.replace('\r\n','\n').replace(' � ',' · ').splitlines()
    blocks=[]; toc=[]; i=0; section=0
    while i<len(lines):
        line=lines[i].strip()
        if not line: i+=1;continue
        if line.startswith('```'):
            code=[];i+=1
            while i<len(lines) and not lines[i].strip().startswith('```'): code.append(lines[i]);i+=1
            blocks.append('<pre><code>'+escape('\n'.join(code))+'</code></pre>');i+=1;continue
        heading=re.match(r'^(#{1,6})\s+(.+)',line)
        if heading:
            level=min(len(heading[1])+1,6) # page title remains the only h1
            section+=1; anchor=f'{report_id}-s{section}'
            blocks.append(f'<h{level} id="{anchor}">{inline(heading[2])}</h{level}>')
            if len(heading[1])==2:toc.append((anchor,heading[2]))
            i+=1;continue
        if line.startswith('|') and i+1<len(lines) and re.match(r'^\s*\|?[\s:|\-]+\|?\s*$',lines[i+1]):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=lines[i].strip().strip('|').split('|')
                if not all(re.fullmatch(r'\s*:?-+:?\s*',c) for c in cells):rows.append(cells)
                i+=1
            html='<div class="table-scroll" tabindex="0" role="region" aria-label="Analysis table"><table><thead><tr>'
            html+=''.join('<th scope="col">'+inline(c.strip())+'</th>' for c in rows[0])+'</tr></thead><tbody>'
            for row in rows[1:]: html+='<tr>'+''.join('<td>'+inline(c.strip())+'</td>' for c in row)+'</tr>'
            blocks.append(html+'</tbody></table></div>');continue
        li=re.match(r'^(\d+\.\s+|[-*]\s+)(.+)',line)
        if li:
            ordered=li[1][0].isdigit();tag='ol' if ordered else 'ul';items=[]
            while i<len(lines):
                item=re.match(r'^\s*(\d+\.\s+|[-*]\s+)(.+)',lines[i])
                if not item:break
                items.append('<li>'+inline(item[2])+'</li>');i+=1
            blocks.append('<'+tag+'>'+''.join(items)+'</'+tag+'>');continue
        if line.startswith('>'):
            quote_lines=[]
            while i<len(lines) and lines[i].strip().startswith('>'):quote_lines.append(lines[i].strip()[1:].strip());i+=1
            blocks.append('<blockquote>'+inline(' '.join(quote_lines))+'</blockquote>');continue
        if re.fullmatch(r'[-*_]{3,}',line):blocks.append('<hr>');i+=1;continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#{1,6}\s|\||```|>|\d+\.\s|[-*]\s)',lines[i].strip()):
            para.append(lines[i].strip());i+=1
        blocks.append('<p>'+inline(' '.join(para))+'</p>')
    return '\n'.join(blocks),toc

thumbdir=OUT/'thumbnails';thumbdir.mkdir(exist_ok=True)
unique={r['sha256']:r for r in images}
def make_thumb(item):
    sha,r=item;dest=thumbdir/(sha[:20]+'.jpg')
    if not dest.exists():
        with Image.open(original_path(r)) as src:
            im=ImageOps.exif_transpose(src).convert('RGB');im.thumbnail((480,600),Image.Resampling.LANCZOS)
            im.save(dest,quality=80,optimize=True)
    return dest

started=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for n,_ in enumerate(pool.map(make_thumb,unique.items()),1):
        if n%100==0: print('Thumbnails',n,'/',len(unique),flush=True)

# Searchable concept descriptions come from report indexes, with flyer notes supplying exact single-image summaries.
concepts={}
obs=OUT/'flyer-observations.txt'
if obs.exists():
    for line in obs.read_text(encoding='utf-8').splitlines():
        if '|' in line:
            n,note=line.split('|',1);concepts[f'F10-{int(n):03d}']=note
for _,_,_,name in reports[1:]:
    for line in (OUT/name).read_text(encoding='utf-8').splitlines():
        if line.startswith('|'):
            ids=re.findall(r'F\d{2}-\d{3}',line)
            if ids:
                clean=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',line)
                clean=re.sub(r'\|',' · ',clean).strip(' ·')
                if len(ids)==1:concepts.setdefault(ids[0],clean[:900])
observations=json.loads((OUT/'image-observations.json').read_text(encoding='utf-8'))
concepts.update({r['id']:r['concept'] for r in observations})
note_sources={r['id']:r['report'] for r in observations}
report_ids={name:rid for rid,_,_,name in reports}

nav=[];articles=[]
for rid,title,sub,name in reports:
    body,toc=markdown((OUT/name).read_text(encoding='utf-8'),rid)
    if rid=='overview' and (OUT/'key-examples.jpg').exists():
        figure='<figure class="example-figure"><a href="key-examples.jpg" target="_blank" rel="noopener"><img src="key-examples.jpg" alt="Six analyzed references comparing benefit metaphors, clothing texture and commentary on designers’ tools" loading="lazy"></a><figcaption>Six examples, six ways to make an idea visible. Select to enlarge.</figcaption></figure>'
        body=body.replace('<h3 id="overview-s2">',figure+'<h3 id="overview-s2">',1)
    nav.append(f'<button type="button" class="report-button{" active" if rid=="overview" else ""}" data-report="{rid}" aria-pressed="{"true" if rid=="overview" else "false"}"><span>{escape(title)}</span><small>{escape(sub)}</small></button>')
    jumps=''.join(f'<a href="#{anchor}">{escape(label)}</a>' for anchor,label in toc)
    articles.append(f'<article class="report" id="report-{rid}" aria-label="{escape(title)}" {"" if rid=="overview" else "hidden"}><div class="report-tools"><span>READ THE ANALYSIS</span><a href="{quote(name)}" download>Download Markdown ↗</a></div><details class="contents"><summary>In this report <span>{len(toc)} sections</span></summary><nav aria-label="Sections in {escape(title)}">{jumps}</nav></details>{body}<a class="back-top" href="#top">Back to top ↑</a></article>')

seen=set();cards=[]
for r in images:
    first=r['sha256'] not in seen;seen.add(r['sha256'])
    count=hash_counts[r['sha256']]
    filename=original_path(r).name
    note=concepts.get(r['id'],'')
    search=' '.join([r['id'],r['folder'],filename,note]).casefold()
    badge=f'<span class="copy-badge">{count} exact copies</span>' if count>1 else ''
    report_source=note_sources.get(r['id'],'READ-ME-ANALYSIS.md')
    report_target=report_ids.get(report_source,'overview')
    cards.append(f'''<article class="image-card" data-folder="{r['folder_id']}" data-hash="{r['sha256']}" data-first="{str(first).lower()}" data-duplicate="{str(count>1).lower()}" data-search="{escape(search,quote=True)}" id="image-{r['id']}">
<a class="image-link" href="{relative_url(original_path(r))}" target="_blank" rel="noopener" aria-label="Open original {r['id']}: {escape(filename,quote=True)}"><img loading="lazy" decoding="async" src="thumbnails/{r['sha256'][:20]}.jpg" alt="{escape(note or filename,quote=True)}" width="{r['width']}" height="{r['height']}">{badge}<span class="open-hint">Open original ↗</span></a>
<div class="image-info"><div class="image-meta"><strong>{r['id']}</strong><span>{r['width']:,} × {r['height']:,}</span></div><p class="image-folder">{escape(r['folder'])}</p><p class="concept-note">{escape(note)}</p><details><summary>File & full note</summary><p class="filename">{escape(filename)}</p>{'<p>'+escape(note)+'</p>' if note else ''}<a href="{relative_url(original_path(r))}" target="_blank" rel="noopener">View original file ↗</a><br><a href="#report-{report_target}">Read the related analysis →</a></details></div></article>''')

folders=''.join(f'<option value="{f["folder_id"]}">{f["folder_id"]} · {escape(f["folder"])} ({f["count"]})</option>' for f in manifest['folders'])
sheetlinks=''.join(f'<details><summary><span>{f["folder_id"]} · {escape(f["folder"])}</span><small>{len(f["sheets"])} sheets</small></summary><div>'+''.join(f'<a href="{relative_url(p)}" target="_blank" rel="noopener">Sheet {n}</a>' for n,p in enumerate(f['sheets'],1))+'</div></details>' for f in manifest['folders'])
heroids=['F10-082','F06-001','F10-116']
hero=''.join(f'<a href="{relative_url(original_path(r))}" target="_blank" rel="noopener"><img src="thumbnails/{r["sha256"][:20]}.jpg" alt="{escape(concepts.get(r["id"],r["id"]),quote=True)}"><span>{r["id"]} ↗</span></a>' for hid in heroids for r in images if r['id']==hid)

css=r'''
:root{--paper:#f5f3ee;--card:#fffefa;--ink:#212c29;--muted:#66716c;--line:#d9ddd5;--accent:#164f43;--soft:#e7eee8;--orange:#c24c26;--radius:16px;--sans:"Segoe UI",Arial,sans-serif;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:95px}body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.65}button,input,select{font:inherit}button,a,input,select,summary{-webkit-tap-highlight-color:transparent}a{color:var(--accent);text-underline-offset:4px}a:hover{color:var(--orange)}button,select,summary{cursor:pointer}:focus-visible{outline:3px solid var(--orange);outline-offset:4px}[hidden]{display:none!important}.skip{position:fixed;left:12px;top:-100px;z-index:100;background:var(--ink);color:white;padding:8px 16px}.skip:focus{top:12px}
.masthead{position:sticky;top:0;z-index:20;backdrop-filter:blur(18px);background:#f5f3eef2;border-bottom:1px solid var(--line)}.topbar{max-width:1580px;margin:auto;padding:16px 40px;display:flex;align-items:center;gap:24px}.brand{font-size:14px;font-weight:700;letter-spacing:.12em;text-decoration:none;color:var(--ink);display:flex;gap:10px;align-items:center}.brand-mark{background:var(--accent);color:white;border-radius:50%;display:grid;place-items:center;width:32px;height:32px;font-family:var(--serif);font-size:22px;letter-spacing:0}.top-tabs{margin-left:auto;display:flex;border:1px solid var(--line);border-radius:999px;padding:4px;gap:4px}.top-tabs button{border:0;background:transparent;color:var(--muted);border-radius:999px;padding:7px 18px;font-size:14px;font-weight:600}.top-tabs button.active{background:var(--ink);color:white}.offline{font-size:12px;color:var(--muted);white-space:nowrap}.offline:before{content:"";display:inline-block;background:#5f8967;width:7px;height:7px;border-radius:50%;margin-right:7px}
.wrap{max-width:1500px;margin:auto;padding:0 40px}.hero{display:grid;grid-template-columns:1.1fr 1fr;gap:50px;align-items:center;padding:65px 0 50px}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.15em;color:var(--orange);text-transform:uppercase;margin:0 0 20px}.hero h1{font-family:var(--serif);font-size:clamp(44px,5.2vw,76px);font-weight:400;line-height:1.06;letter-spacing:-.05em;margin:0 0 26px}.hero h1 em{font-weight:400;color:var(--accent)}.hero .intro{max-width:590px;font-size:18px;line-height:1.65;color:var(--muted);margin:0}.hero-art{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;align-items:center}.hero-art a{position:relative;border-radius:12px;overflow:hidden;box-shadow:0 12px 30px #21332a15;display:block;background:#eee}.hero-art a:nth-child(2){transform:translateY(-22px)}.hero-art img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}.hero-art span{position:absolute;bottom:8px;left:8px;padding:2px 7px;border-radius:5px;background:#ffffffde;color:#24372e;font-size:10px;font-weight:700}.stats{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin-bottom:48px}.stat{padding:20px 20px 20px 0}.stat strong{font-family:var(--serif);font-size:37px;font-weight:400;line-height:1.1;display:block}.stat span{display:block;color:var(--muted);font-size:13px;margin-top:5px}.stat+.stat{border-left:1px solid var(--line);padding-left:30px}.reader-layout{display:grid;grid-template-columns:242px minmax(0,1fr);gap:42px;align-items:start}.reader-nav{position:sticky;top:100px}.nav-label{font-size:11px;letter-spacing:.14em;font-weight:700;color:var(--muted);margin:0 0 12px}.report-button{width:100%;border:1px solid transparent;background:none;display:block;text-align:left;padding:12px 14px;border-radius:10px;margin-bottom:7px;color:var(--ink)}.report-button span{font-size:14px;font-weight:650;display:block}.report-button small{display:block;font-size:11px;color:var(--muted);margin-top:3px}.report-button:hover{background:#e8ece6}.report-button.active{background:var(--accent);color:white}.report-button.active small{color:#c7d9d2}.nav-foot{border-top:1px solid var(--line);margin-top:20px;padding:20px 12px}.nav-foot p{font-size:12px;color:var(--muted);line-height:1.6}.nav-foot a{font-size:12px}.report{background:var(--card);padding:35px 46px 45px;border:1px solid var(--line);border-radius:var(--radius);min-width:0}.report-tools{display:flex;justify-content:space-between;align-items:center;gap:15px;font-size:11px;letter-spacing:.08em;color:var(--muted);padding-bottom:20px;border-bottom:1px solid var(--line)}.report-tools a{letter-spacing:0;font-size:12px}.report h2{font-family:var(--serif);font-size:39px;line-height:1.18;font-weight:400;letter-spacing:-.025em;margin:32px 0 24px}.report h3{font-size:23px;line-height:1.35;font-weight:600;margin:44px 0 18px;letter-spacing:-.015em}.report h4{font-size:18px;line-height:1.45;font-weight:650;margin:30px 0 14px}.report p{margin:0 0 20px;font-size:15px;line-height:1.8}.report strong{font-weight:650}.report ul,.report ol{padding-left:24px;font-size:15px}.report li{margin-bottom:13px}.report code{font-size:.85em;background:#edf0e9;padding:2px 5px;border-radius:4px;overflow-wrap:anywhere}.report pre{overflow:auto;background:var(--soft);padding:20px;border-radius:8px}.report pre code{padding:0}.report blockquote{margin:25px 0;padding:8px 24px;border-left:3px solid var(--accent);background:var(--soft)}.report img{max-width:100%;height:auto}.table-scroll{max-width:100%;overflow:auto;border:1px solid var(--line);border-radius:9px;margin:24px 0 30px}.report table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.6}.report th{background:var(--soft);font-weight:650;text-align:left;min-width:110px}.report th,.report td{padding:14px 16px;vertical-align:top;border-bottom:1px solid var(--line)}.report td{min-width:120px;overflow-wrap:anywhere}.report tr:last-child td{border-bottom:0}.report tr:nth-child(even) td{background:#f7f8f3}.report table a{overflow-wrap:anywhere}.contents{margin:20px 0 30px;background:#f2f5ee;border-radius:9px;padding:12px 15px;font-size:13px}.contents summary{font-weight:600;display:list-item}.contents summary span{float:right;font-size:11px;color:var(--muted);font-weight:400}.contents nav{display:grid;gap:8px;padding:16px 0 4px}.contents a{font-size:12px;line-height:1.5}.back-top{display:inline-block;margin-top:30px;font-size:12px}.library-heading{padding:55px 0 30px;max-width:820px}.library-heading h1{font-family:var(--serif);font-size:52px;letter-spacing:-.035em;font-weight:400;line-height:1.15;margin:0 0 18px}.library-heading p{color:var(--muted);margin:0}.filters{display:grid;grid-template-columns:1.3fr 1fr .75fr auto;gap:15px;background:var(--card);border:1px solid var(--line);padding:20px;border-radius:14px}.field label{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:var(--muted);display:block;margin-bottom:6px;font-weight:650}.field input,.field select{width:100%;border:1px solid #c9d1c7;border-radius:7px;padding:10px 11px;background:#fffefa;color:var(--ink);font-size:13px;min-height:44px}.reset{align-self:end;border:1px solid var(--line);color:var(--accent);background:var(--soft);border-radius:7px;height:44px;padding:0 18px;font-size:13px;font-weight:600}.results-line{display:flex;gap:20px;align-items:center;justify-content:space-between;padding:22px 2px 18px;font-size:13px;color:var(--muted)}.results-line strong{color:var(--ink)}.gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px}.image-card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;min-width:0}.image-link{position:relative;display:flex;align-items:center;justify-content:center;height:322px;background:#e8eae4;overflow:hidden}.image-link img{width:100%;height:100%;object-fit:contain;transition:transform .2s}.image-link:hover img{transform:scale(1.025)}.copy-badge{position:absolute;top:10px;left:10px;background:#fffdf2ec;color:#5e5a43;box-shadow:0 2px 5px #0001;font-size:10px;line-height:1.5;padding:3px 7px;border-radius:5px}.open-hint{position:absolute;right:10px;bottom:10px;background:#1e382eea;color:white;font-size:10px;padding:5px 8px;border-radius:5px;opacity:0;transition:opacity .15s}.image-link:hover .open-hint,.image-link:focus-visible .open-hint{opacity:1}.image-info{padding:14px 15px}.image-meta{display:flex;justify-content:space-between;gap:8px;align-items:center;line-height:1.4}.image-meta strong{font-size:13px;color:var(--accent)}.image-meta span{font-size:10px;color:var(--muted);white-space:nowrap}.image-folder{font-size:11px;color:var(--muted);margin:7px 0 9px;line-height:1.5;overflow-wrap:anywhere}.image-info details{font-size:11px;border-top:1px solid #e4e7df;padding-top:8px}.image-info summary{color:var(--ink);font-weight:600}.image-info details p{line-height:1.6;font-size:11px;overflow-wrap:anywhere}.filename{color:var(--muted)}.empty{padding:70px 20px;text-align:center;background:var(--card);border:1px dashed var(--line);border-radius:12px;color:var(--muted)}.resources{padding:55px 0 15px}.resources h2{font-family:var(--serif);font-size:34px;font-weight:400;margin:0 0 12px}.resources>p{font-size:14px;color:var(--muted)}.downloads{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0 30px}.downloads a{display:block;border:1px solid var(--line);border-radius:8px;padding:10px 14px;background:var(--card);text-decoration:none;font-size:13px}.sheets{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.sheets details{border:1px solid var(--line);border-radius:9px;background:var(--card);padding:12px 15px;font-size:12px}.sheets summary{display:flex;justify-content:space-between;gap:12px}.sheets summary small{white-space:nowrap;color:var(--muted)}.sheets details>div{display:flex;gap:10px;flex-wrap:wrap;padding-top:15px}.sheets a{font-size:11px}.footer{max-width:1500px;margin:55px auto 0;padding:25px 40px 35px;border-top:1px solid var(--line);font-size:11px;color:var(--muted);display:flex;justify-content:space-between;gap:20px}.footer p{margin:0}.foot-note{max-width:840px}noscript{display:block;background:#fff1d6;padding:14px 25px;font-size:13px}.mobile-only{display:none}
@media(min-width:1550px){.gallery{grid-template-columns:repeat(5,minmax(0,1fr))}.image-link{height:315px}}@media(max-width:1100px){.reader-layout{grid-template-columns:210px minmax(0,1fr);gap:25px}.report{padding:25px 30px}.gallery{grid-template-columns:repeat(3,minmax(0,1fr))}.filters{grid-template-columns:1fr 1fr}.reset{align-self:end}.hero{gap:25px}.image-link{height:315px}}@media(max-width:780px){.topbar{padding:13px 20px;gap:12px}.offline{display:none}.brand{font-size:11px;letter-spacing:.08em}.brand-mark{width:28px;height:28px}.top-tabs button{font-size:12px;padding:6px 12px}.wrap{padding:0 20px}.hero{grid-template-columns:1fr;gap:35px;padding:35px 0}.hero h1{font-size:55px;max-width:600px}.hero .intro{font-size:16px}.hero-art{max-width:600px;margin-top:10px}.hero-art img{aspect-ratio:4/4.7}.hero-art a:nth-child(2){transform:translateY(-10px)}.stats{margin-bottom:25px}.stat{padding:16px 10px 16px 0}.stat strong{font-size:29px}.stat span{font-size:10px}.stat+.stat{padding-left:15px}.reader-layout{display:block}.reader-nav{position:static;margin-bottom:22px}.report-nav-items{display:flex;gap:8px;overflow:auto;padding:3px 0 10px}.report-button{width:auto;flex:0 0 175px;margin:0}.nav-foot{display:none}.report{padding:20px 23px;border-radius:12px}.report h2{font-size:31px}.report h3{font-size:22px;margin-top:34px}.report p{font-size:14px}.report-tools{font-size:9px}.report-tools a{font-size:10px}.contents summary span{float:none;margin-left:10px}.gallery{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.image-link{height:310px}.image-info{padding:12px}.image-meta{align-items:start;flex-direction:column;gap:2px}.filters{padding:15px;gap:12px}.field:first-child{grid-column:1/-1}.field:nth-child(2){grid-column:1/-1}.filters{grid-template-columns:1fr auto}.results-line{font-size:11px;gap:12px}.library-heading{padding:35px 0 25px}.library-heading h1{font-size:42px}.sheets{grid-template-columns:1fr}.footer{padding:22px 20px 30px;display:block}.footer p+p{margin-top:10px}.open-hint{opacity:1}}
@media(max-width:430px){.hero h1{font-size:46px}.hero-art{gap:8px}.gallery{gap:10px}.image-link{height:235px}.image-folder{font-size:10px}.image-info{padding:10px}.brand{font-size:10px}.top-tabs button{padding:6px 10px}.topbar{padding:12px 14px}.wrap{padding:0 14px}.report{padding:18px}.stat strong{font-size:26px}.stat span{font-size:9px}.stat+.stat{padding-left:10px}.results-line{align-items:flex-start;flex-direction:column;gap:3px}.report-tools{align-items:flex-start;flex-direction:column;gap:7px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}@media print{.masthead,.reader-nav,.hero-art,.top-tabs,.contents,.report-tools,.back-top,.footer,.resources{display:none!important}.hero{display:block;padding:20px 0}.hero h1{font-size:36px}.reader-layout{display:block}.wrap{padding:0}.report{border:0;padding:0}.report[hidden]{display:block!important}#library-panel{display:none!important}.table-scroll{overflow:visible}body{background:white}.report h3{break-after:avoid}.report table{font-size:9px}.report p{font-size:11px}}
'''

js=r'''
const topButtons=[...document.querySelectorAll('[data-panel]')];
const panelNodes={analysis:document.getElementById('analysis-panel'),library:document.getElementById('library-panel')};
function showPanel(name,focus=false){for(const [key,node]of Object.entries(panelNodes))node.hidden=key!==name;for(const b of topButtons){b.classList.toggle('active',b.dataset.panel===name);b.setAttribute('aria-pressed',String(b.dataset.panel===name));}if(focus){document.getElementById(name==='library'?'search':'top').focus({preventScroll:true});window.scrollTo({top:0,behavior:'instant'});}}
topButtons.forEach(b=>b.addEventListener('click',()=>{showPanel(b.dataset.panel,true);history.replaceState(null,'',b.dataset.panel==='library'?'#library':'#analysis')}));
const reportButtons=[...document.querySelectorAll('[data-report]')];
function showReport(id,scroll=true){document.querySelectorAll('.report').forEach(r=>r.hidden=r.id!=='report-'+id);reportButtons.forEach(b=>{b.classList.toggle('active',b.dataset.report===id);b.setAttribute('aria-pressed',String(b.dataset.report===id));});if(scroll){document.querySelector('.reader-layout').scrollIntoView({block:'start'});}}
reportButtons.forEach(b=>b.addEventListener('click',()=>{showReport(b.dataset.report);history.replaceState(null,'','#report-'+b.dataset.report)}));
const cards=[...document.querySelectorAll('.image-card')],search=document.getElementById('search'),folder=document.getElementById('folder'),copies=document.getElementById('copies'),count=document.getElementById('result-count'),empty=document.getElementById('empty');
function filter(){const terms=search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);let visible=0;const shown=new Set();for(const c of cards){const base=(!folder.value||c.dataset.folder===folder.value)&&terms.every(t=>c.dataset.search.includes(t))&&(copies.value!=='duplicates'||c.dataset.duplicate==='true');const hit=base&&(copies.value!=='unique'||!shown.has(c.dataset.hash));c.hidden=!hit;if(hit){visible++;shown.add(c.dataset.hash);}}count.textContent=visible.toLocaleString();empty.hidden=visible!==0;}
let timer;search.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(filter,100)});folder.addEventListener('change',filter);copies.addEventListener('change',filter);document.getElementById('reset').addEventListener('click',()=>{search.value='';folder.value='';copies.value='all';filter();search.focus()});
document.addEventListener('keydown',e=>{if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){e.preventDefault();showPanel('library');search.focus()}if(e.key==='Escape'&&document.activeElement===search){search.value='';filter()}});
function followHash(){const h=decodeURIComponent(location.hash.slice(1));if(h==='library'){showPanel('library');}else if(h.startsWith('report-')){showPanel('analysis');const id=h.slice(7);if(reportButtons.some(b=>b.dataset.report===id))showReport(id,false);}else if(h.startsWith('image-F')){showPanel('library');search.value=h.slice(6);filter();}else{for(const id of ['overview','fashion','culture','products','flyer'])if(h.startsWith(id+'-s')){showPanel('analysis');showReport(id,false);}}}
window.addEventListener('hashchange',followHash);followHash();filter();
'''

css+='\n.concept-note{font-size:12px;line-height:1.6;margin:0 0 12px;color:#42534b}.example-figure{margin:30px 0}.example-figure img{display:block;width:100%;max-width:100%;height:auto;border-radius:9px}.example-figure figcaption{font-size:11px;color:var(--muted);margin-top:9px}'
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A close reading of 573 design references across 23 folders, with complete reports and a searchable offline image library."><title>Behind the visual — Design Reference Study</title><style>{css}</style></head>
<body><a class="skip" href="#main-content">Skip to content</a><header class="masthead"><div class="topbar"><a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">d</span>DESIGN REFERENCE STUDY</a><div class="top-tabs" role="group" aria-label="Choose view"><button type="button" class="active" data-panel="analysis" aria-pressed="true">Analysis</button><button type="button" data-panel="library" aria-pressed="false">Image library</button></div><span class="offline">Available offline</span></div></header>
<noscript>The full overview and all images remain available. Enable JavaScript to switch reports and filter the library; the original Markdown reports are linked below.</noscript>
<main class="wrap" id="main-content"><section id="analysis-panel"><div class="hero" id="top" tabindex="-1"><div><p class="eyebrow">A close reading · 29 November 2026</p><h1>Behind the visual.<br><em>Inside the idea.</em></h1><p class="intro">What 573 images reveal about how designers build attention, emotion and meaning—and where a clever concept needs a more careful finish.</p></div><div class="hero-art" aria-label="Three examples from the collection">{hero}</div></div><div class="stats" aria-label="Review scope"><div class="stat"><strong>573</strong><span>images visually reviewed</span></div><div class="stat"><strong>23</strong><span>folders explored</span></div><div class="stat"><strong>501</strong><span>byte-distinct files</span></div><div class="stat"><strong>74</strong><span>contact sheets inspected</span></div></div><div class="reader-layout"><aside class="reader-nav"><p class="nav-label">EXPLORE THE FINDINGS</p><nav class="report-nav-items" aria-label="Analysis reports">{''.join(nav)}</nav><div class="nav-foot"><p>Visible choices are evidence. Designer intentions and viewer responses are interpretations.</p><a href="#resources">Files & contact sheets ↓</a></div></aside><div class="report-area">{''.join(articles)}</div></div></section>
<section id="library-panel" hidden aria-label="Searchable image library"><div class="library-heading"><p class="eyebrow">The complete collection</p><h1>Look closer.</h1><p>Browse every original by folder, search a concept or image ID, and compare exact copies. Select a thumbnail to open the original file.</p></div><form class="filters" role="search" onsubmit="return false"><div class="field"><label for="search">Search the collection</label><input id="search" type="search" autocomplete="off" placeholder="Try “father”, “F10-116”, or a filename"></div><div class="field"><label for="folder">Folder</label><select id="folder"><option value="">All 23 folders</option>{folders}</select></div><div class="field"><label for="copies">Exact file copies</label><select id="copies"><option value="all">Show all files</option><option value="unique">One per exact file</option><option value="duplicates">Files with exact copies</option></select></div><button type="button" class="reset" id="reset">Reset</button></form><div class="results-line"><span aria-live="polite" aria-atomic="true"><strong id="result-count">573</strong> of 573 images</span><span>Press / to search · Esc to clear · Original dimensions shown</span></div><p class="empty" id="empty" hidden>No images match. Try a broader word or reset the filters.</p><div class="gallery" id="gallery">{''.join(cards)}</div></section>
<section class="resources" id="resources"><p class="eyebrow">Keep exploring</p><h2>The working files.</h2><p>All reports, the complete file inventory, and 74 labeled contact sheets. Original images remain in their source folders.</p><div class="downloads"><a href="READ-ME-ANALYSIS.md" download>Main analysis ↓</a><a href="image-inventory.csv" download>Image inventory · CSV ↓</a><a href="manifest.json" download>Manifest · JSON ↓</a><a href="fashion-winter-sport-analysis.md" download>Fashion report ↓</a><a href="culture-concept-analysis.md" download>Culture report ↓</a><a href="product-analysis.md" download>Product report ↓</a><a href="flyer-analysis.md" download>Conceptual report ↓</a><a href="build_gallery.py" download>Gallery builder · Python ↓</a></div><div class="sheets">{sheetlinks}</div></section></main><footer class="footer"><p class="foot-note">Based on the local collection in {escape(SOURCE_ROOT_TEXT)}. Full-composition review of every image, with selected enlarged readings. This is an interpretation of the work, not a diagnosis of its makers or a measurement of advertising performance.</p><p>573 images · 23 folders<br>29 November 2026</p></footer><script>{js}</script></body></html>'''
(OUT/'index.html').write_text(page,encoding='utf-8')

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for key in ('href','src'):
            if key in attrs:self.links.append(attrs[key])
parser=Links();parser.feed(page)
missing=[];local=0
for link in parser.links:
    if link.startswith(('http://','https://','mailto:','#','data:')):continue
    path=OUT/unquote(link.split('#',1)[0]);local+=1
    if not path.exists():missing.append(link)
result={'html':'index.html','image_cards':len(images),'distinct_thumbnails':len(unique),'local_link_references_checked':local,'missing_local_links':sorted(set(missing)),'thumbnail_bytes':sum(p.stat().st_size for p in thumbdir.glob('*.jpg')),'build_seconds':round(time.time()-started,1)}
(OUT/'gallery-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
if missing:raise SystemExit('Missing local links')
