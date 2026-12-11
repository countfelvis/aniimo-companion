"""Generate an unpublished beta candidate with the production beta's existing auth.
Usage: python scripts/prepare-season2-beta.py BETA_CHECKOUT NEW_OUTPUT_DIRECTORY
Run from any directory. This script never deploys or contacts the cloud.
"""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
BETA_REF = "5fa1936c23ffc7703aadfa779c82c22d77b54b6d"
OLD_DEV = "aniimo-dev-v710rc426::"
BETA = "aniimo-beta-v02::"

def once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Unexpected build input near {before[:75]!r}")
    return source.replace(before, after, 1)

def block(source, tag, identifier):
    pattern = rf'<{tag}\b[^>]*\bid="{re.escape(identifier)}"[^>]*>[\s\S]*?</{tag}>'
    hits = re.findall(pattern, source)
    if len(hits) != 1:
        raise ValueError(f"Expected exactly one {identifier} block in certified beta")
    return hits[0]

def line(source, prefix):
    hits = [item for item in source.splitlines() if item.startswith(prefix)]
    if len(hits) != 1:
        raise ValueError(f"Expected one line starting {prefix!r}")
    return hits[0]

def build(beta_ref, output):
    if output.exists():
        raise ValueError("Use a new output directory; existing builds won't be overwritten.")
    beta = subprocess.check_output(["git", "-C", str(beta_ref), "show", f"{BETA_REF}:index.html"]).decode("utf-8")
    raw_dev = (DEV/"index.html").read_text(encoding="utf-8")
    raw_dev, changed = re.subn(r"DEV 7\.1\.0 RC54\.\d+", "BETA 0.9.47", raw_dev)
    if changed != 6:
        raise ValueError("Expected six version labels in the dev build")
    raw_dev = once(raw_dev, '<title>Aniimo Companion — Collection</title>', '<title>Aniimo Companion: Season 2</title>')
    raw_dev = once(raw_dev, '<small>ANIIMO COMPANION <span class="version-mark">', '<small>ANIIMO COMPANION: SEASON 2 <span class="version-mark">')
    html = raw_dev.replace(OLD_DEV+"aniimo-companion-dev-v155-data", "aniimo-companion-v1").replace(OLD_DEV, BETA)
    html = once(html, "let startupBlocked37=false, data;", line(beta,"let startupBlocked37"))
    html = once(html, line(html,'try{const raw=localStorage.getItem("aniimo-companion-v1")'), line(beta,'try{const raw=localStorage.getItem("aniimo-companion-v1")'))
    # Keep beta's cloud restore account/revision guards and saved-collection event.
    signature = "function previewBackup(v,label='Backup import'){"
    html = once(html, signature, line(beta,"function previewBackup("))
    dev_apply = line(html," $('applyBackup').onclick=()=>{const before=JSON.stringify(data),after=JSON.stringify(next)")
    html = once(html, dev_apply, line(beta," $('applyBackup').onclick=()=>{if(cloudGuard"))
    html = once(html, " lastSavedSnapshot=snapshot;rc383DiskBaseline=snapshot;\n", " lastSavedSnapshot=snapshot;rc383DiskBaseline=snapshot;\n window.dispatchEvent(new Event('aniimo:collection-saved'));\n")
    auth = block(beta,"script","beta-discord-sync")
    if "p_environment: 'beta'" not in auth or "flowType:'pkce'" not in auth or "aniimo-beta-social-account-v1" not in auth:
        raise ValueError("Missing beta cloud contract")
    html += "\n"+block(beta,"style","beta-login-dialog-hotfix")+"\n"+auth+"\n"
    sw = (DEV/"sw.js").read_text(encoding="utf-8")
    sw, n = re.subn(r"VERSION='aniimo-codex-(season2-release\d+)',PREFIX='aniimo-codex-'", r"VERSION='aniimo-beta-\1',PREFIX='aniimo-beta-season2-'", sw)
    if n != 1:
        raise ValueError("Expected one versioned dev service worker prefix")
    paths = [p for directory in ("assets","data","styles","scripts","portrait-packs") for p in (DEV/directory).rglob("*")
             if p.is_file() and p.suffix.lower() not in {".pyc",".py",".cjs",".md"}]
    total = sum(p.stat().st_size for p in paths)+len(html.encode())+len(sw.encode())
    if total >= 25_000_000:
        raise ValueError(f"Candidate exceeds cap: {total:,} bytes")
    output.mkdir(parents=True)
    (output/"index.html").write_text(html, encoding="utf-8")
    (output/"sw.js").write_text(sw, encoding="utf-8")
    for p in paths:
        target = output/p.relative_to(DEV)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p,target)
    print(f"Prepared unpublished beta candidate: {total:,} bytes")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("beta_checkout",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    build(args.beta_checkout,args.output)
