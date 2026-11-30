from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];s=json.loads((R/'experiments/reference-claim-v2/original-file-seals.json').read_text())
for f,h in s['files'].items():
 b=subprocess.check_output(['git','show','HEAD:'+f],cwd=R);assert hashlib.sha256(b).hexdigest()==s['git_blobs'][f],f
 assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h or (R/f).read_bytes()==b,f
print('All57 original local files and Git blobs preserved.')
