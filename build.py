#!/usr/bin/env python3
"""Build an accessible static site with Python's standard library only."""
from pathlib import Path
from string import Template
from html import escape as e
import json, shutil, os
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'dist'
if OUT.exists():shutil.rmtree(OUT)
(OUT/'files').mkdir(parents=True)
(OUT/'assets').mkdir()
for f in ROOT.iterdir():
 if f.is_file() and f.suffix.lower() in ['.pdf','.png','.jpeg','.svg','.css']:
  shutil.copyfile(f,OUT/('files' if f.suffix.lower()=='.pdf' else 'assets')/f.name)
def load(name):return json.loads((ROOT/f'{name}.json').read_text())
p=load('profile')
papers=[q for q in load('papers') if q.get('visible',True)]
by_id={q['id']:q for q in papers};teach=load('teaching');service=load('service')
base=Template((ROOT/'base.html').read_text())
nav=[('','Home'),('research','Research'),('teaching','Teaching'),('service','Academic Service'),('contact','Contact')]
site=os.environ.get('SITE_URL','https://yanbinxu.com').rstrip('/')
def link(url,prefix):return e(url if url.startswith(('https:','mailto:','#')) else prefix+url)
def render(slug,body,description,cls='content-page'):
 prefix='../' if slug else './'; title=next(label for s,label in nav if s==slug)
 navigation=''.join(f'<a href="{prefix}{s+"/" if s else "index.html"}"'+(' aria-current="page"' if s==slug else '')+f'>{label}</a>' for s,label in nav)
 footer_contact='' if slug=='contact' else f'<a href="mailto:{e(p["email"])}">{e(p["email"])}</a>'
 html=base.substitute(title=e(title+' | '+p['name'] if slug else p['name']+' | Economist'),description=e(description),canonical=e(site+'/'+(slug+'/' if slug else '')),prefix=prefix,navigation=navigation,body=body,pageclass=cls,footer_contact=footer_contact)
 dest=OUT/slug/'index.html';dest.parent.mkdir(exist_ok=True);dest.write_text(html)
def heading(title,desc,label=''):
 paragraphs=desc if isinstance(desc,list) else [desc]
 intro=''.join(f'<p class="lede">{e(text)}</p>' for text in paragraphs if text)
 eyebrow=f'<p class="eyebrow">{e(label)}</p>' if label else ''
 return f'<div class="page-heading">{eyebrow}<h1>{e(title)}</h1>{intro}</div>'
def status_html(text):
 return e(text).replace("Job-market paper", '<strong style="font-weight:600;color:#284c60">Job-market paper</strong>')
OWNER_NAMES={'Yanbin Xu','Tracy Xu','Yanbin Tracy Xu','Yanbin (Tracy) Xu'}

def project_credits(q):
 # Preserve published order and roles in machine-readable credits, including solo work.
 raw=q['authors']
 contributors=raw.startswith('Contributors: ')
 role='contributor' if contributors else 'author'
 names=raw.removeprefix('Contributors: ').replace(', and ', ', ').split(', ')
 metadata=''.join(f'<meta itemprop="{role}" content="{e(name)}">' for name in names)
 others=[name for name in names if name not in OWNER_NAMES]
 if not others:
  return metadata
 byline=' and '.join(others) if len(others)<=2 else ', '.join(others[:-1])+', and '+others[-1]
 label='Other contributors: ' if contributors else 'with '
 return metadata+f'<p class="authors">{label}{e(byline)}</p>'

def project_meta(q):
 citation=q['citation']
 if citation.startswith('With '):
  citation=citation.split(' · ',1)[1]
 return project_credits(q)+f'<p class="meta">{status_html(citation)}</p>'

def summary_card(q):
 return f'<article class="selected" itemscope itemtype="https://schema.org/CreativeWork"><h3><a href="research/#{q["id"]}"><span itemprop="name">{e(q["title"])}</span></a></h3><p class="finding">{e(q["sentence"])}</p>{project_meta(q)}</article>'
home=f'''<section class="hero"><div><p class="eyebrow">Productivity, technology, and economic development</p><h1>Yanbin <span>(Tracy)</span> Xu</h1><p class="role">{e(p['role'])}<br>{e(p['institute'])}, {e(p['university'])}</p><p class="bio">{e(p['bio'])}</p><p>{e(p['methods'])}</p><div class="actions"><a class="button" href="research/">Explore research →</a><a href="{e(p['cv_path'])}" download>Download CV (PDF)</a><a href="contact/">Contact</a></div></div><aside><img class="portrait" src="assets/portrait.jpeg" alt="Portrait of Yanbin (Tracy) Xu" width="768" height="1024"><p class="portrait-note">{e(p['education'])}</p></aside></section><section class="section-row"><h2>Selected research</h2><div>{''.join(summary_card(by_id[k]) for k in p['featured'] if k in by_id)}<a href="research/">All papers and policy research →</a></div></section>
<section class="section-row"><h2>AI, trade, and economic development</h2><div><p>{e(p['agenda'])}</p><a href="research/#ai-economics">Explore the research agenda</a></div></section>'''
render('',home,'Yanbin (Tracy) Xu studies productivity, technological change, and economic development across firms, regions, and countries.','home')
groups=['Peer-Reviewed Publications','Working Papers','Policy Research and Reports','Work in Progress']
ids=['publications','working-papers','policy','work-in-progress']
research=heading('Research',p['research_intro'])
agenda=by_id['ai-economics']
def section_links(title,links,cls):
 anchors=''.join(f'<a href="#{key}">{e(label)}</a>' for key,label in links)
 return f'<div class="{cls}"><p class="eyebrow">{title}</p>{anchors}</div>'

def theme_heading(theme):
 prop=' itemprop="name"' if theme['id']=='ai-economics' else ''
 return (f'<h2 class="group-heading"{prop}>{e(theme["title"])}</h2>'
         f'<p class="topics">{e(theme["topics"])}</p>'
         f'<p class="question"><em>{e(theme["question"])}</em></p>')

research+='<div class="research-layout"><aside class="section-nav" role="navigation" aria-label="Research sections">'
research+=section_links('Research themes',[(t['id'],t['label']) for t in [agenda]+p['themes']],'theme-links')
research+=section_links('Browse by status',zip(ids,['Publications','Working Papers','Policy Research & Reports','Work in Progress']),'status-links')
research+='</aside><div>'
research+='<article id="ai-economics" class="agenda research-group" itemscope itemtype="https://schema.org/CreativeWork">'
research+=theme_heading(agenda)
research+=f'<p class="meta">{e(agenda["citation"])}</p>'
research+=''.join('<p>'+e(t)+'</p>' for t in agenda['summary'].split('\n\n'))
research+=f'{project_credits(agenda)}</article>'
for theme in p['themes']:
 research+=f'<section class="research-group" id="{theme["id"]}">{theme_heading(theme)}'
 for q in [x for x in papers if x['area']==theme['title']]:
  research+=f'<article class="paper" id="{q["id"]}" itemscope itemtype="https://schema.org/CreativeWork"><h3 itemprop="name">{e(q["title"])}</h3><p class="finding">{e(q["sentence"])}</p>'
  research+=project_meta(q)
  if q.get('document_title'):research+=f'<p class="meta">Full report title: {e(q["document_title"])}</p>'
  if q['links']:research+='<div class="paper-links">'+''.join(f'<a href="{link(a["url"],"../")}">{e(a["label"])}</a>' for a in q['links'])+'</div>'
  summary=e(q['summary'])
  for phrase in q.get('summary_emphasis',[]):
   summary=summary.replace(e(phrase),'<strong>'+e(phrase)+'</strong>')
  paragraphs=''.join('<p>'+paragraph+'</p>' for paragraph in summary.split('\n\n'))
  research+='<details'+(' open' if q.get('summary_open') else '')+'><summary>Research summary</summary>'+paragraphs+'</details>'
  if q.get('highlight'):
   highlight=q['highlight'];hid=q['id']+'-highlight'
   research+=f'<details><summary>View research figure</summary><figure class="research-highlight" aria-labelledby="{hid}-title" aria-describedby="{hid}-caption"><h4 id="{hid}-title">{e(highlight["title"])}</h4>'
   if highlight['type']=='decomposition':
    research+='<div class="decomposition-scale" aria-hidden="true"><span>0%</span><span>100%</span></div><ul class="decomposition-bars">'
    for label,value in highlight['values']:
     research+=f'<li><div class="bar-label"><span>{e(label)}</span><strong>{value}%</strong></div><div class="bar-track" aria-hidden="true"><span style="width:{value}%"></span></div></li>'
    research+='</ul>'
   else:
    research+='<div class="outcome-panels">'
    for value,unit,label in highlight['values']:
     research+=f'<div class="outcome-panel"><p class="outcome-value">{e(value)}<span>{e(unit)}</span></p><p class="outcome-label">{e(label)}</p></div>'
    research+='</div>'
   research+=f'<figcaption id="{hid}-caption">{e(highlight["caption"])}</figcaption></figure></details>'
  if q.get('findings'):
   items=''.join(f'<li><strong>{e(title)}.</strong> {e(body)}</li>' for title,body in q['findings'])
   research+=f'<details><summary>Key findings</summary><ul>{items}</ul></details>'
  for fig in q.get('figures',[]):
   src='../'+e(fig['path'])
   max_width='100%' if fig.get('full_width') else '520px'
   research+=f'<details><summary>{e(fig["title"])}</summary><figure><a href="{src}"><img style="width:100%;max-width:{max_width};height:auto" src="{src}" alt="{e(fig["alt"])}"></a><figcaption style="font-size:14px">{e(fig["caption"])}</figcaption></figure></details>'
  if q.get('figure'):
   f=q['figure'];caption=(e(f['caption_intro'])+'<br><br>' if f.get('caption_intro') else '')+e(f['caption']);research+=f'<details><summary>View research figure</summary><figure><img loading="lazy" src="../{e(f["path"])}" alt="{e(f["alt"])}"><figcaption>{caption}</figcaption></figure></details>'
  research+='</article>'
 research+='</section>'
research+='<section id="status"><h2>Browse by status</h2>'
for gid,group in zip(ids,groups):
 research+=f'<h3 id="{gid}">{group}</h3><ul>'
 for q in papers:
  if q['category']==group:
   research+=f'<li><a href="#{q["id"]}">{e(q["title"])}</a></li>'
 research+='</ul>'
research+='</section></div></div>'
render('research',research,'Research on technology adoption, labor mobility, and innovation, with a developing agenda on AI and international trade.')
t=heading('Teaching',p['teaching_intro'])+'<div class="narrow">'
for role in ['Instructor','Teaching assistant']:
 t+=f'<section class="teaching-group"><h2>{"Instructor" if role=="Instructor" else "Teaching Assistant"}</h2>'
 for q in teach:
  if q['role']==role:t+=f'<div class="course"><span class="term">{e(q["term"])}</span><div><h3>{e(q["course"])}</h3>{('<p class="meta">'+e(q['description'])+'</p>') if q.get('description') else ''}</div></div>'
 t+='</section>'
if p.get('teaching_statement'):t+=f'<a href="{link(p["teaching_statement"],"../")}">Teaching statement (PDF)</a>'
t+='</div>';render('teaching',t,'Instructor and teaching assistant experience at Georgetown University.')
s=heading('Academic service','Conference organization and contributions to the research community.')+'<div class="narrow"><section class="service-group"><h2>Conference organization</h2>'
for q in service['organizing']:s+=f'<div class="service-entry"><h3>{e(q["event"])}</h3><p class="meta">{e(q["role"])}</p></div>'
s+='<p>'+e(service['organization_description'])+'</p><p>'+e(service['responsibilities'])+'</p>'
s+='</section><section class="service-group"><h2>Journal refereeing</h2>'+''.join('<div class="service-entry">'+e(x)+'</div>' for x in service['refereeing'])+'</section>'
if service['presentations']:
 s+='<section class="service-group"><h2>Selected conference presentations and seminars</h2>'
 migration_talks=[q for q in service['presentations'] if q['group']=='Migration paper']
 s+='<h3><a href="../research/#migration">'+e(migration_talks[0]['title'])+'</a></h3>'
 for q in migration_talks:s+=f'<div class="course"><span class="term">{e(q["date"])}</span><div>{e(q["event"])}</div></div>'
 s+='</section><section class="service-group"><h2>Other presentations</h2>'
 for q in service['presentations']:
  if q['group']=='Other presentations':s+=f'<div class="course"><span class="term">{e(q["date"])}</span><div><h3>{e(q["title"])}</h3><p class="meta">{e(q["event"])}</p></div></div>'
 s+='</section>'
s+='</div>';render('service',s,'Academic service, conference organization, and journal refereeing.')
c=heading('Contact','')+f'''<div class="contact-grid"><div><p class="eyebrow">Email</p><a class="contact-email" href="mailto:{e(p['email'])}">{e(p['email'])}</a><div class="contact-links"><a href="{e(p['scholar'])}">Google Scholar ↗</a><a href="{e(p['github'])}">GitHub ↗</a></div></div><div><h2>{e(p['role'])}</h2><p>{e(p['institute'])}<br>{e(p['university'])}<br>Washington, DC</p></div></div>'''
render('contact',c,'Contact Yanbin (Tracy) Xu at the Knight–Georgetown Institute, Georgetown University.')
# Keep existing inbound asset URLs working after the domain cutover.
for old,new in load('legacy-assets').items():
 dest=OUT/old;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OUT/new,dest)
(OUT/'.nojekyll').touch()
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+site+'/'+(s+'/' if s else '')+'</loc></url>' for s,_ in nav)+'</urlset>')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+site+'/sitemap.xml\n')
print('Built five pages in',OUT)
