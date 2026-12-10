from pathlib import Path
import requests, re, json
ROOT=Path(__file__).resolve().parent
targets={
 'talaver-view':'https://acnsci.org/journal/index.php/jec/article/view/586/657',
 'luckner-record':'https://repositum.tuwien.at/handle/20.500.12708/58429',
 'luckner-acm':'https://dl.acm.org/doi/pdf/10.1145/3328320.3328379',
 'song-acm':'https://dl.acm.org/doi/pdf/10.1145/3341525.3387370',
 'sun-publisher':'https://www.sciopen.com/article/10.26599/TST.2018.9010109',
}
for name,url in targets.items():
 try:
  r=requests.get(url,timeout=35)
  print(name,r.status_code,r.headers.get('content-type'),r.url)
  if r.content.startswith(b'%PDF'):
   (ROOT/(name+'.pdf')).write_bytes(r.content)
  elif r.ok:
   (ROOT/(name+'.html')).write_text(r.text,encoding='utf-8')
   links=re.findall(r'(?:href|src)=["\']([^"\']+)',r.text)
   print('\n'.join(x for x in links if any(w in x.lower() for w in ['pdf','download','bitstream'])))
 except Exception as e:
  print(name,type(e).__name__,str(e)[:160])
