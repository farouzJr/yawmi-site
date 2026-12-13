from pathlib import Path
import sys,re
from urllib.parse import urlparse
if len(sys.argv)!=2 or urlparse(sys.argv[1]).scheme!='https' or not urlparse(sys.argv[1]).netloc: raise SystemExit('Usage: python scripts/set-site-url.py https://your-deployed-domain/')
url=sys.argv[1].rstrip('/')+'/'
if any(c in url for c in '<>"\''): raise SystemExit('Invalid URL')
p=Path(__file__).resolve().parents[1]; h=p/'index.html'; s=h.read_text();s=re.sub(r'<(?:meta property="og:(?:url|image)" content="[^"]*"|link rel="canonical" href="[^"]*")>','',s);s=s.replace('<title>',f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:image" content="{url}og-image.png"><title>');h.write_text(s)
(p/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {url}sitemap.xml\n');(p/'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{url}</loc></url></urlset>')
