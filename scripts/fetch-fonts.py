#!/usr/bin/env python3
"""Fetch open-source fonts from Google Fonts into the project before deployment.
Run from anywhere with Python 3 and internet. Existing files are overwritten only
once the entire new stylesheet and font download succeeds. No secrets required.
"""
from pathlib import Path
from urllib.request import Request,urlopen
import re,hashlib
root=Path(__file__).resolve().parents[1]
folder=root/'fonts'; folder.mkdir(exist_ok=True)
url='https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap'
ua='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':ua}),timeout=30) as response: return response.read()
css=fetch(url).decode(); links=set(re.findall(r'url\((https://fonts\.gstatic\.com/[^)]+)\)',css))
if not links: raise SystemExit('No font files returned; existing stylesheet left intact.')
for link in sorted(links):
    name=hashlib.sha256(link.encode()).hexdigest()[:20]+'.woff2'; data=fetch(link)
    if data[:4]!=b'wOF2': raise SystemExit('Expected WOFF2: '+link)
    (folder/name).write_bytes(data);css=css.replace(link,'./fonts/'+name)
# Preserve licenses from upstream font directories.
for family in ['ibmplexsansarabic','manrope']:
    (folder/(family+'-OFL.txt')).write_bytes(fetch('https://raw.githubusercontent.com/google/fonts/main/ofl/'+family+'/OFL.txt'))
(root/'fonts.css').write_text('/* Self-hosted font CSS. See OFL license files in fonts/. */\n'+css,encoding='utf-8')
(root/'font-cache.json').write_text(__import__('json').dumps(['./fonts/'+hashlib.sha256(x.encode()).hexdigest()[:20]+'.woff2' for x in sorted(links)]))
print('Downloaded',len(links),'font subsets. Commit fonts/ and fonts.css, then deploy.')
