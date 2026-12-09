"""Document intake: untrusted text, bounded chunks, human-reviewed candidates."""
from assessment_intake import propose, digest, FACTS, CONTEXT
from pathlib import PurePath
import io
import base64
import zipfile

MAX_BYTES=5_000_000
MAX_TEXT=160_000
MAX_SOURCES=8
CHUNK=5000

def read_document(name, encoded):
    raw=base64.b64decode(encoded,validate=True)
    if len(raw)>MAX_BYTES: raise ValueError("File exceeds 5 MB")
    ext=PurePath(name).suffix.lower()
    if ext in {".txt",".md",".csv"}:
        return [("text",raw.decode("utf-8-sig"))]
    if ext==".pdf":
        from pypdf import PdfReader
        pdf=PdfReader(io.BytesIO(raw))
        if len(pdf.pages)>200: raise ValueError("PDF exceeds 200 pages")
        return [(f"page {i+1}",p.extract_text() or "") for i,p in enumerate(pdf.pages)]
    if ext in {".docx",".pptx",".xlsx"}:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if sum(x.file_size for x in z.infolist())>30_000_000:
                raise ValueError("Expanded document too large")
        if ext==".docx":
            from docx import Document
            d=Document(io.BytesIO(raw))
            return [("paragraphs and tables","\n".join([p.text for p in d.paragraphs]+[" | ".join(c.text for c in r.cells) for t in d.tables for r in t.rows]))]
        if ext==".pptx":
            from pptx import Presentation
            return [(f"slide {i+1}","\n".join(s.text for s in slide.shapes if s.has_text_frame)) for i,slide in enumerate(Presentation(io.BytesIO(raw)).slides)]
        from openpyxl import load_workbook
        w=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
        try:
            return [(s.title,"\n".join(" | ".join(str(c) if c is not None else "" for c in r) for r in s.iter_rows(max_row=min(s.max_row or 1,2000),max_col=min(s.max_column or 1,50),values_only=True))) for s in w]
        finally: w.close()
    raise ValueError("Unsupported file format: "+ext)

def chunks(text):
    start=0
    while start<len(text):
        end=min(start+CHUNK,len(text))
        if end<len(text):
            split=text.rfind("\n",start+CHUNK//2,end)
            if split>start: end=split+1
        yield start,text[start:end]
        if end==len(text): break
        start=max(start+1,end-250)

def analyse_sources(description, documents, model_call):
    if len(documents)>MAX_SOURCES: raise ValueError("At most eight files")
    sources=[]
    if description.strip(): sources.append(("Project description",[("text",description)]))
    for d in documents:
        sources.append((d["name"],read_document(d["name"],d["data"])))
    total=sum(len(t) for _,parts in sources for _,t in parts)
    if not total or total>MAX_TEXT: raise ValueError("Combined extracted text must be 1–160000 characters; split larger projects.")
    candidates={}; conflicts={}; rejected=[]; inventory=[]; failures=[]
    for i,(name,parts) in enumerate(sources):
        sid=f"S{i+1}"
        inventory.append({"id":sid,"name":name,"characters":sum(len(t) for _,t in parts),"sha256":digest("\n".join(t for _,t in parts))})
        if not any(t.strip() for _,t in parts):
            failures.append({"source":sid,"reason":"No extractable text; OCR not available"})
        for section,text in parts:
            for offset,chunk in chunks(text):
                if not chunk.strip(): continue
                try: result=propose(chunk,model_call)
                except Exception:
                    failures.append({"source":sid,"section":section,"offset":offset,"reason":"Extraction failed"});continue
                if not result["proposals"]:
                    failures.append({"source":sid,"section":section,"offset":offset,"reason":"No validated candidates"})
                rejected.extend({"source":sid,**r} for r in result["rejected_proposals"])
                for key,p in result["proposals"].items():
                    entry={**p,"source_id":sid,"source_name":name,"section":section,"offset":offset+chunk.index(p["quote"])}
                    candidates.setdefault(key,[]).append(entry)
    merged={}
    for key,entries in candidates.items():
        values={str(e["value"]).strip().casefold() for e in entries}
        if len(values)>1:
            conflicts[key]=entries
        else:
            merged[key]={**entries[0],"supporting_sources":entries}
    # Compact digest-bearing description, not a replacement for source evidence.
    summary=description.strip()[:3000] or "Document-based project assessment"
    summary+="\n\nSource candidates (unverified):\n"
    for key,p in merged.items():
        summary+=f"{key}: {p['value']}\n"
    summary=summary[:8000]
    return {"schema":"TECREG_assess_intake_v1","description":summary,"description_sha256":digest(summary),
            "proposals":merged,"rejected_proposals":rejected,"source_inventory":inventory,"source_conflicts":conflicts,
            "source_failures":failures,"questions":{k:v for k,v in {**FACTS,**CONTEXT}.items() if k not in merged},
            "extraction_diagnostics":{"status":"source_review_required","attempts":[]},
            "review":{"acknowledged":False,"facts":{},"context":{}},
            "notice":"Document claims are unverified. Conflicts require human resolution; no automatic chronology inference."}
