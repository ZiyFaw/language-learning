#!/usr/bin/env python3
"""Retrieve exact research artifacts. Writes under this directory only; no installs."""
from pathlib import Path
import hashlib, urllib.request, zipfile
ROOT=Path(__file__).resolve().parent
ITEMS=[
 ('wordfreq-3.1.1-py3-none-any.whl','https://files.pythonhosted.org/packages/24/61/62835c475d69872d30689f284497853fe33fe1d6dd18f57346d13305861d/wordfreq-3.1.1-py3-none-any.whl','4b1c6ecffc6198be3396d5cf871c4423ca71c907c231348d352dd54d62b97473'),
 ('SUBTLEX-CH-WF.zip','https://www.ugent.be/pp/experimentele-psychologie/en/research/documents/subtlexch/subtlexchwf.zip',None)]

def main():
 import json
 records=json.loads((ROOT/'source-records.json').read_text())['sources']
 subtlex=next(s for s in records if s['source_id']=='subtlex-ch-2010')
 (ROOT/'snapshots').mkdir(exist_ok=True)
 for name,url,expected in ITEMS:
  if name=='SUBTLEX-CH-WF.zip':expected=subtlex['artifact']['sha256']
  dest=ROOT/'snapshots'/name
  if not dest.exists():
   with urllib.request.urlopen(url,timeout=60) as response: data=response.read()
  else:data=dest.read_bytes()
  actual=hashlib.sha256(data).hexdigest()
  if actual!=expected:raise ValueError(f'Source changed: {name}: {actual}; do not update pin silently')
  dest.write_bytes(data)
  print(name,actual)
 with zipfile.ZipFile(ROOT/'snapshots/wordfreq-3.1.1-py3-none-any.whl') as z:
  data=z.read('wordfreq/data/large_zh.msgpack.gz')
  assert hashlib.sha256(data).hexdigest()=='e079d7aaff1cfb92874850cb3ffbc7b611af939d9d671c1cbda932d968467cdd'
 print('Verified selected Chinese package member.')
if __name__=='__main__':main()
