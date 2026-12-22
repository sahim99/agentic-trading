"""Run offline paper batches from one or more CSVs, with deterministic durable results.
Schedule on a local machine/VM if fresh licensed CSV files are delivered there.
"""
from pathlib import Path
import argparse,json,os,tempfile
from .engine import replay

def run(paths,outdir):
    outdir.mkdir(parents=True,exist_ok=True)
    for p in paths:
        raw=p.read_text(encoding="utf-8")
        result=replay(raw,source="Imported local quote CSV — provenance unverified")
        dst=outdir/(result["id"]+".json")
        if not dst.exists():
            fd,temp=tempfile.mkstemp(prefix=".paper-",dir=outdir)
            try:
                with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(result,f,separators=(",",":"));f.flush();os.fsync(f.fileno())
                os.replace(temp,dst)
            finally:
                if os.path.exists(temp):os.unlink(temp)
        print(f'{p.name}: {result["trades"]} closed paper trades; net P&L {result["net_pnl"]:.2f}; result {dst.name}')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input",nargs="+",type=Path,help="CSV files or directories")
    ap.add_argument("--out",default=Path("data/replays"),type=Path)
    a=ap.parse_args(); paths=[]
    for p in a.input:
        paths.extend(sorted(p.glob("*.csv")) if p.is_dir() else [p])
    if not paths:ap.error("No CSV files found")
    run(paths,a.out)
if __name__=="__main__":main()
