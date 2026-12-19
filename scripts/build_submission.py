from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"yearlens-ai-submission.zip"
INCLUDE=["app.py","asgi.py","requirements.txt","README.md",".python-version",".vercelignore",".env.example",".gitignore","core","ui","scripts","tests"]
EXCLUDE={"__pycache__",".pytest_cache",".venv","venv",".git",".vercel","browser-fixtures"}
files=[]
for item in INCLUDE:
 p=ROOT/item
 if p.is_file(): files.append(p)
 elif p.exists():
  for f in p.rglob("*"):
   if f.is_file() and not any(x in EXCLUDE for x in f.parts) and f.suffix not in {".pyc",".zip"} and f.name!=".env": files.append(f)
with ZipFile(OUT,"w",ZIP_DEFLATED) as z:
 for f in files: z.write(f,f.relative_to(ROOT))
size=OUT.stat().st_size
print(f"ZIP size: {size:,} bytes ({size/1024/1024:.2f} MiB)")
print("Contents:")
with ZipFile(OUT) as z:
 for n in z.namelist(): print(n)
if size>=5*1024*1024: raise SystemExit("Archive exceeds 5 MiB target")
