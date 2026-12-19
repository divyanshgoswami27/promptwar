import io, json, re
from pypdf import PdfReader

MAX_BYTES=10*1024*1024
MAX_TOTAL_BYTES=25*1024*1024
ALLOWED={"pdf","csv","txt","json"}

def ingest_files(files):
    out=[]; total=0
    for f in files:
        name=f.name; ext=name.rsplit(".",1)[-1].lower() if "." in name else ""
        raw=f.getvalue()
        total += len(raw)
        if total>MAX_TOTAL_BYTES: raise ValueError("Combined uploads exceed 25 MB.")
        if ext not in ALLOWED: raise ValueError(f"Unsupported file type: {name}")
        if len(raw)>MAX_BYTES: raise ValueError(f"{name} exceeds 10 MB.")
        if b"\x00" in raw and ext!="pdf": raise ValueError(f"{name} is not valid text data.")
        if ext=="pdf":
            try:
                reader=PdfReader(io.BytesIO(raw), strict=True)
                if reader.is_encrypted: raise ValueError("Encrypted PDFs are not supported.")
                for i,p in enumerate(reader.pages):
                    txt=p.extract_text() or ""
                    if txt.strip(): out.append({"source":name,"ref":f"page {i+1}","text":txt,"kind":"text"})
            except Exception as e: raise ValueError(f"Could not read {name}: {e}")
        elif ext=="csv":
            try:
                frame=__import__("pandas").read_csv(io.BytesIO(raw), on_bad_lines="error").fillna("")
                for i,row in frame.iterrows(): out.append({"source":name,"ref":f"row {i+2}","text":"; ".join(f"{k}: {v}" for k,v in row.items() if str(v).strip()),"kind":"row","data":row.to_dict()})
            except Exception as e: raise ValueError(f"Could not parse {name}: {e}")
        elif ext=="json":
            try: obj=json.loads(raw.decode("utf-8-sig"))
            except Exception as e: raise ValueError(f"Could not parse {name}: {e}")
            vals=obj if isinstance(obj,list) else [obj]
            for i,v in enumerate(vals): out.append({"source":name,"ref":f"record {i+1}","text":json.dumps(v,ensure_ascii=False),"kind":"row","data":v if isinstance(v,dict) else {"value":v}})
        else:
            try: content=raw.decode("utf-8-sig")
            except UnicodeDecodeError as e: raise ValueError(f"{name} must be UTF-8 text: {e}")
            for i,chunk in enumerate(_chunks(content)):
                if chunk.strip(): out.append({"source":name,"ref":f"section {i+1}","text":chunk,"kind":"text"})
    return out

def _chunks(text, size=1200, overlap=150):
    paragraphs=re.split(r"\n\s*\n",text)
    out=[]; cur=""
    for p in paragraphs:
        while len(p)>size:
            if cur: out.append(cur); cur=""
            out.append(p[:size]); p=p[size-overlap:]
        if len(cur)+len(p)>size and cur: out.append(cur); cur=""
        cur=(cur+"\n"+p).strip()
    if cur: out.append(cur)
    return out
