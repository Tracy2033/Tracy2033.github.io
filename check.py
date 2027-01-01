"""Verify generated internal destinations, anchors, PDF signatures and key content."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json, re
from html import unescape
root=Path(__file__).resolve().parent/'dist'
class Page(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=set();self.h1=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   assert a['id'] not in self.ids, a['id']
   self.ids.add(a['id'])
  if tag=='h1':self.h1+=1
  if tag in ('a','img','link'):
   u=a.get('href',a.get('src'))
   if u:self.links.append(u)
pages={}
for f in root.rglob('*.html'):
 p=Page();p.feed(f.read_text());pages[f.resolve()]=p;assert p.h1==1,f
checked=0
for f,p in pages.items():
 for u in p.links:
  s=urlsplit(u)
  if s.scheme or s.netloc:continue
  target=(f.parent/unquote(s.path)).resolve() if s.path else f
  if target.is_dir():target=target/'index.html'
  assert target.exists(),f'{f}: missing {u}'
  if s.fragment and target in pages:assert s.fragment in pages[target].ids,f'{f}: missing anchor {u}'
  checked+=1
pdfs=list(root.rglob('*.pdf'))
for f in pdfs:assert f.read_bytes().startswith(b'%PDF-'),f
records=json.loads((root.parent/'papers.json').read_text())
hidden=[q for q in records if not q.get('visible',True)]
assert [q['id'] for q in hidden]==['digital-skills']
papers=[q for q in records if q.get('visible',True)]
for file in root.rglob('*'):
 if file.suffix in {'.html','.json','.xml','.js','.txt'}:
  text=file.read_text()
  assert all(q['id'] not in text and q['title'] not in text for q in hidden),file
research=(root/'research/index.html').read_text()
for p in papers:assert f'id="{p["id"]}"' in research
assert len(papers)==10
assert 'productivity growth and uneven economic development' in research
assert 'comparative advantage, international specialization' in research
home=(root/'index.html').read_text()
for file in pages:
 html=file.read_text()
 assert html.count('<footer>')==1 and html.count('mailto:')==1,file
assert re.findall(r'<h3><a href="research/#([^"]+)"',home)==['market-opening','migration','electricity']
assert 'research/#ai-economics' in home
assert re.findall(r'<article [^>]*id="([^"]+)"',research)==[
 'ai-economics','electricity','ds4ll','classroom','migration',
 'high-speed-rail','market-opening','contestability','dma-review','google-search']
assert research.count('<figure')==6 and research.count('>Research summary</summary>')==9
assert [q['id'] for q in papers if 'Job-market paper' in q['citation']]==['market-opening']
assert home.count('Job-market paper')==research.count('Job-market paper')==1
assert all(f'id="{key}"' in research for key in ('technology','spatial','innovation'))
sidebar=research.split('<aside class="section-nav"',1)[1].split('</aside>',1)[0]
assert [(key,unescape(text)) for key,text in re.findall(r'<a href="#([^"]+)">([^<]+)</a>',sidebar)]==[
 ('ai-economics','AI, Trade & Development'),('technology','Technology & Human Capital'),
 ('spatial','Spatial Economics & Growth'),('innovation','Competition & Innovation'),
 ('publications','Publications'),('working-papers','Working Papers'),
 ('policy','Policy Research & Reports'),('work-in-progress','Work in Progress')]
assert re.findall(r'<h2 class="group-heading"[^>]*>(.*?)</h2>',research)==[
 'AI, International Trade, and Economic Development','Technology Diffusion and Human Capital',
 'Labor Mobility and Spatial Growth','Market Structure, Competition, and Innovation']
assert research.count('<p class="topics">')==4
assert len(re.findall(r'<p class="question"><em>[^<]+[?]</em></p>',research))==4
assert 'My work on electricity asks' not in research and 'Consider a firm' in research
index=research.split('<section id="status">')[1]
for key,category in [('publications','Peer-Reviewed Publications'),('working-papers','Working Papers'),
                     ('policy','Policy Research and Reports'),('work-in-progress','Work in Progress')]:
 block=index.split(f'<h3 id="{key}">{category}</h3>')[1].split('</ul>')[0]
 assert sorted(re.findall(r'href="#([^"]+)"',block))==sorted(q['id'] for q in papers if q['category']==category)
for q in papers:
 links=q['links']
 if not any(a['url'].endswith('.pdf') for a in links):continue
 if q['id']=='market-opening':
  assert [(a['label'],a['url']) for a in links[:2]]==[('Working Paper','files/market-opening.pdf'),('Online Appendix','files/market-opening-appendix.pdf')]
  assert len(q['figures'])==2 and len(q['findings'])==5
  continue
 label='Report (PDF)' if q['category']=='Policy Research and Reports' else 'Paper (PDF)'
 assert links[0]['url'].endswith('.pdf') and links[0]['label']==label,q['id']
report=next(q for q in papers if q['id']=='ds4ll')
assert report['category']=='Policy Research and Reports' and '212 schools' in report['summary']
assert 'pending' not in research.lower() and '300 secondary schools' not in research
assert 'World Bank report, 2026.' in research and index.count('href="#ds4ll"')==1
expected={
 'electricity':'with Moussa P. Blimpo and Agnieszka Postepska',
 'contestability':'with Zhiyang Cheng and Amr Yakout',
 'ds4ll':'with Saurav Dev Bhatta and Gulmira Sultanova',
}
for page in (home,research):
 for card in re.findall(r'<article (.*?)</article>',page,re.S):
  key=re.search(r'(?:id="|href="research/#)([^"]+)',card)[1]
  record=next(q for q in papers if q['id']==key)
  role='contributor' if key=='google-search' else 'author'
  names=re.findall(f'<meta itemprop="{role}" content="([^"]+)">',card)
  assert list(map(unescape,names))==record['authors'].removeprefix('Contributors: ').replace(', and ', ', ').split(', ')
  visible=unescape(re.sub('<[^>]+>','',card))
  lines=re.findall(r'<p class="authors">(.*?)</p>',card)
  assert len(lines)==int(len(names)>1),key
  if key in expected:assert lines==[expected[key]]
  if lines:assert lines[0].startswith('Other contributors: ' if key=='google-search' else 'with ')
  for name in names:
   assert visible.count(unescape(name))==(0 if name.endswith(' Xu') else 1),key
print(f'PASS: {len(pages)} pages, {checked} internal links/assets, {len(pdfs)} PDFs, 9 studies/reports and 1 agenda.')
