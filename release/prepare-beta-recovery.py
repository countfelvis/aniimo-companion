"""Reproducibly build a read-only beta rollback directory. Never deploys."""
import argparse,hashlib,json
from pathlib import Path
source=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path)
args=parser.parse_args()
args.output.mkdir(parents=True,exist_ok=False)
hashes={}
for name,template in [('index.html','beta-recovery.html'),('sw.js','beta-recovery-sw.js')]:
    binary=(source/template).read_bytes()
    (args.output/name).write_bytes(binary)
    hashes[name]=hashlib.sha256(binary).hexdigest()
print(json.dumps(hashes,indent=2))
