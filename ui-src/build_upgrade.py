"""Build a claim review around frozen exact reference comparisons."""
from pathlib import Path
import subprocess,tempfile,shutil,json,hashlib,base64
R=Path(__file__).resolve().parents[1];S=R/'site-v2'
if S.exists():shutil.rmtree(S)
S.mkdir()
with tempfile.TemporaryDirectory(prefix='reference-original-') as directory:
 t=Path(directory)
 for name in subprocess.check_output(['git','ls-files','-z'],cwd=R).decode().split('\0'):
  if not name or name.startswith(('ui-src/','experiments/reference-claim-v2/')):continue
  p=t/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show','HEAD:'+name],cwd=R))
 subprocess.run(['python3','website/build.py'],cwd=t,check=True)
 shutil.copytree(t/'website/dist',S/'original')
 (S/'original/.nojekyll').unlink(missing_ok=True)
 shutil.copytree(t/'website/fonts',S/'fonts')
p=json.loads((R/'website/data.json').read_text());data={'schema':1,'features':p['features'],'protocol_sha256':p['protocol_sha256'],'source_data_sha256':hashlib.sha256((R/'website/data.json').read_bytes()).hexdigest(),'cases':[{'id':c['id'],'institution':c['institution'],'rank':c['rank'],'all':c['exact'],'upper':c['references']['upper']['phi'],'lower':c['references']['lower']['phi'],'counts':{'all':188,'upper':len(c['references']['upper']['ids']),'lower':len(c['references']['lower']['ids'])}} for c in p['cases']]}
raw=(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n').encode();(S/'data.json').write_bytes(raw)
sha=hashlib.sha256(raw).hexdigest();js=(R/'ui-src/review.mjs').read_bytes();integrity='sha256-'+base64.b64encode(hashlib.sha256(js).digest()).decode()
html=(R/'ui-src/template.html').read_text().replace('<!--CSS-->',(R/'website/style.css').read_text()+(R/'ui-src/review.css').read_text()).replace('<!--EDITOR-->',(R/'website/editor.html').read_text()).replace('EVIDENCE_SHA',sha).replace('REVIEW_INTEGRITY',integrity)
(S/'index.html').write_text(html);(S/'review.mjs').write_bytes(js)
print('Built48 exact-reference claim cases; SHA',sha)
