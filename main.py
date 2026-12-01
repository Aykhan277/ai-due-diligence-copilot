from __future__ import annotations

import csv, io, json, os, re, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).parent
DATA = Path(os.environ.get("DATA_FILE", str(ROOT / "data.json")))
app = FastAPI(title="AI Due Diligence Copilot", version="0.1.0")

def now(): return datetime.now(timezone.utc).isoformat()

def demo_data():
    docs = [
      ("FY2023 Annual Financial Statements.txt", "Annual statements", [
        "FY2023 audited financial statements. Revenue was $42.0 million, gross profit $13.4 million, operating expenses $10.1 million, EBITDA $3.3 million, net income $1.4 million. Cash and equivalents were $4.8 million; total assets $31.0 million; total liabilities $18.0 million; total debt $8.0 million.",
        "Cash flow from operations was $2.2 million. Capital expenditures were $2.0 million. The company maintains a $12 million revolving credit facility, of which $7 million was drawn at year end. A customer representing 19% of revenue renewed its contract for one year."]),
      ("FY2024 Annual Financial Statements.txt", "Annual statements", [
        "FY2024 financial statements. Revenue was $48.5 million, gross profit $14.6 million, operating expenses $12.4 million, EBITDA $2.2 million, net income $0.4 million. Cash and equivalents were $3.1 million; total assets $34.0 million; total liabilities $22.0 million; total debt $11.0 million.",
        "Cash flow from operations was $0.6 million. Capital expenditures were $3.4 million. Inventory increased 28% while revenue increased 15%. A covenant amendment was obtained in December. The largest customer represented 24% of revenue."]),
      ("FY2025 Annual Financial Statements.txt", "Annual statements", [
        "FY2025 management-prepared financial statements (unaudited). Revenue was $55.2 million, gross profit $15.5 million, operating expenses $15.0 million, EBITDA $0.5 million, net income was a loss of $1.3 million. Cash and equivalents were $1.6 million; total assets $38.0 million; total liabilities $28.5 million; total debt $14.0 million.",
        "Cash flow from operations was negative $1.1 million. Capital expenditures were $4.2 million. The company was not in compliance with its leverage covenant at year end and received a waiver through June 30, 2026. One customer represented 27% of revenue. These figures are fictional demo information."]),
      ("Investor Presentation.txt", "Investor presentation", ["Northstar Industrial Systems designs and services industrial automation and condition-monitoring systems. Management targets 12% annual growth through retrofit projects, recurring service contracts, and expansion into food processing.", "The presentation describes a $9 million qualified pipeline for the next 12 months. Pipeline is a management estimate, not contracted revenue. 68% of FY2025 sales came from the top five customers. Management plans to invest in a new Midwest service center."]),
      ("Management Overview.txt", "Management overview", ["Northstar Industrial Systems is a fictional, privately held industrial automation provider founded in 2008. It employs approximately 185 people across two facilities.", "Management reports difficulty hiring controls engineers and estimates 14 open technical roles. Supplier lead times for key controllers have increased from 8 to 16 weeks. No independent verification of these estimates is included in the demo materials."]),
      ("Operational Performance Report.txt", "Operations report", ["FY2025 on-time delivery was 82%, down from 91% in FY2024. Warranty claims were 3.8% of shipped equipment value, compared with an internal target below 2.5%.", "A production system migration caused a six-week backlog in Q2 FY2025. Management says backlog normalized by year end. The report does not include third-party customer satisfaction results."])
    ]
    out=[]
    for name,kind,parts in docs:
        for i,body in enumerate(parts,1): out.append({"id":str(uuid.uuid4()),"document":name,"type":kind,"location":f"Page {i}","text":body,"created_at":"Demo"})
    return {"documents":out,"uploaded":[],"messages":[],"reports":[]}

def load():
    if not DATA.exists(): return demo_data()
    try: return json.loads(DATA.read_text(encoding="utf-8"))
    except Exception: return demo_data()

def save(db):
    DATA.parent.mkdir(parents=True,exist_ok=True)
    DATA.write_text(json.dumps(db,ensure_ascii=False,indent=2),encoding="utf-8")
db=load()

def extract(name: str, raw: bytes):
    ext=Path(name).suffix.lower()
    if ext==".pdf":
        try:
            import fitz
            pdf=fitz.open(stream=raw,filetype="pdf")
            return [(f"Page {i+1}",p.get_text()) for i,p in enumerate(pdf)]
        except ImportError: raise HTTPException(400,"PDF processing requires PyMuPDF. Install requirements.txt and restart.")
        except Exception as e: raise HTTPException(400,f"Could not read PDF: {e}")
    if ext==".docx":
        try:
            from docx import Document
            d=Document(io.BytesIO(raw)); return [(f"Page {i+1}",p.text) for i,p in enumerate(d.paragraphs) if p.text.strip()]
        except ImportError: raise HTTPException(400,"DOCX processing requires python-docx. Install requirements.txt and restart.")
        except Exception as e: raise HTTPException(400,f"Could not read DOCX: {e}")
    if ext in (".xlsx",".xls"):
        try:
            import openpyxl
            w=openpyxl.load_workbook(io.BytesIO(raw),data_only=True,read_only=True)
            return [(f"Sheet: {s.title}","\n".join(" | ".join(str(c) if c is not None else "" for c in row) for row in s.iter_rows(values_only=True))) for s in w.worksheets]
        except ImportError: raise HTTPException(400,"Spreadsheet processing requires openpyxl. Install requirements.txt and restart.")
        except Exception as e: raise HTTPException(400,f"Could not read spreadsheet: {e}")
    text=raw.decode("utf-8-sig",errors="replace")
    if ext==".csv":
        rows=list(csv.reader(io.StringIO(text))); text="\n".join(" | ".join(row) for row in rows)
    return [(f"Page {i//2800+1}",text[i:i+2800]) for i in range(0,len(text),2800) if text[i:i+2800].strip()] or [("Page 1","")]

@app.get("/api/health")
def health(): return {"status":"ok","mode":"deterministic demo","documents":len(db["documents"])}

@app.get("/api/workspace")
def workspace():
    metrics=[]
    for year,vals in [(2023,[42,13.4,3.3,1.4,4.8,8]),(2024,[48.5,14.6,2.2,.4,3.1,11]),(2025,[55.2,15.5,.5,-1.3,1.6,14])]:
        metrics.append(dict(year=year,revenue=vals[0],gross_profit=vals[1],ebitda=vals[2],net_income=vals[3],cash=vals[4],debt=vals[5]))
    return {"company":"Northstar Industrial Systems","fictional":True,"metrics":metrics,"documents":db["documents"],"uploaded":db["uploaded"],"risks":risks(),"reports":db["reports"]}

def risks():
    sources={x["document"]:x for x in db["documents"]}
    def r(title,category,severity,desc,impact,follow,doc,term):
        src=next((x for x in db["documents"] if x["document"]==doc and term.lower() in x["text"].lower()),None)
        return {"title":title,"category":category,"severity":severity,"description":desc,"impact":impact,"follow_up":follow,"source":src}
    return [
      r("Liquidity and covenant pressure","Financial","Critical","Cash fell from $4.8m to $1.6m while debt rose to $14m; FY2025 operating cash flow was negative and a covenant waiver expires June 30, 2026.","Refinancing constraints could limit operations or require new capital.","What is the lender-approved liquidity and covenant forecast after the waiver expires?","FY2025 Annual Financial Statements.txt","not in compliance"),
      r("Margin compression","Financial","High","Revenue grew, but EBITDA declined from $3.3m to $0.5m across the three reported years.","Growth may not translate into sustainable earnings or debt service capacity.","Which cost drivers explain the EBITDA decline, and what validated recovery actions exist?","FY2025 Annual Financial Statements.txt","EBITDA was $0.5"),
      r("Customer concentration","Market","High","One customer represented 27% of FY2025 revenue; the top five represented 68% of sales.","A lost or delayed account could materially reduce revenue and cash flow.","What are renewal dates, margins, and termination rights for the top accounts?","FY2025 Annual Financial Statements.txt","27% of revenue"),
      r("Delivery and warranty deterioration","Operational","Medium","On-time delivery fell to 82% and warranty claims reached 3.8% against an internal target below 2.5%.","Service costs, customer retention and reputation may be affected.","Have delivery and warranty rates improved since year end, and what evidence supports that?","Operational Performance Report.txt","on-time delivery was 82%"),
      r("Supplier and hiring constraints","Operational","Medium","Controller lead times doubled to 16 weeks and 14 technical roles were reported open.","Capacity and project schedules may be constrained.","Which critical components have qualified alternate suppliers?","Management Overview.txt","lead times for key controllers")
    ]

def retrieve(q,limit=5):
    terms=[x for x in re.findall(r"[a-z0-9]+",q.lower()) if len(x)>2]
    scored=[]
    for d in db["documents"]:
        text=d["text"].lower(); score=sum(text.count(t) for t in terms)
        if score: scored.append((score,d))
    return [x[1] for x in sorted(scored,key=lambda x:-x[0])[:limit]]

class Ask(BaseModel): question:str

@app.post("/api/chat")
def chat(body:Ask):
    q=body.question.strip()
    if not q: raise HTTPException(400,"Enter a question.")
    found=retrieve(q)
    # Expand common analytical prompts to evidence selected from the demo corpus.
    if any(w in q.lower() for w in ["risk","biggest","financial health"]):
        found=[x for x in db["documents"] if x["document"] in ["FY2025 Annual Financial Statements.txt","FY2024 Annual Financial Statements.txt","Operational Performance Report.txt"]]
    if not found: answer="I could not find supporting evidence in the available documents. Add relevant source material before relying on an answer."
    else: answer="The retrieved documents contain the following relevant evidence. This deterministic demo does not generate independent conclusions; review the excerpts and verify the underlying source documents before making decisions."
    msg={"id":str(uuid.uuid4()),"question":q,"answer":answer,"sources":found,"confidence":"Evidence found" if found else "Insufficient evidence","created_at":now()}
    db["messages"].append(msg); save(db); return msg

@app.post("/api/documents")
async def upload(file:UploadFile=File(...)):
    name=Path(file.filename or "upload.txt").name
    if Path(name).suffix.lower() not in {".pdf",".docx",".txt",".csv",".xlsx",".xls"}: raise HTTPException(400,"Supported formats: PDF, DOCX, TXT, CSV, XLSX, XLS.")
    raw=await file.read()
    if len(raw)>25*1024*1024: raise HTTPException(413,"Maximum file size is 25 MB.")
    pieces=extract(name,raw); count=0
    for loc,content in pieces:
        content=re.sub(r"\s+"," ",content).strip()
        for i in range(0,len(content),1200):
            chunk=content[i:i+1200]
            if chunk: db["documents"].append({"id":str(uuid.uuid4()),"document":name,"type":"Uploaded","location":loc,"text":chunk,"created_at":now()}); count+=1
    item={"name":name,"status":"Processed" if count else "No text found","chunks":count,"created_at":now()}
    db["uploaded"].append(item); save(db); return item

@app.delete("/api/documents/{name}")
def delete_document(name:str):
    before=len(db["documents"]); db["documents"]=[x for x in db["documents"] if x["document"]!=name]
    db["uploaded"]=[x for x in db["uploaded"] if x["name"]!=name]
    if before==len(db["documents"]): raise HTTPException(404,"Document not found")
    save(db); return {"deleted":name}

@app.post("/api/reports")
def make_report():
    report={"id":str(uuid.uuid4()),"title":"Northstar Industrial Systems — Due Diligence Brief","created_at":now(),"assessment":"The available fictional demo materials indicate meaningful liquidity, leverage and customer concentration exposures alongside growth in revenue. FY2025 statements are management-prepared and unaudited. This evidence is incomplete and is not investment advice or a recommendation.","risks":risks()}
    db["reports"].append(report); save(db); return report

@app.get("/api/reports/{report_id}.md")
def report_md(report_id:str):
    rep=next((r for r in db["reports"] if r["id"]==report_id),None)
    if not rep: raise HTTPException(404,"Report not found")
    body=["# Northstar Industrial Systems — Due Diligence Brief","\n> Fictional demo information. Not investment advice.\n","## Executive summary",rep["assessment"],"\n## Financial performance\n\n| Year | Revenue ($m) | Gross profit ($m) | EBITDA ($m) | Net income ($m) | Cash ($m) | Debt ($m) |\n|---|---:|---:|---:|---:|---:|---:|"]
    body += [f"| {y} | {rev} | {gp} | {ebitda} | {ni} | {cash} | {debt} |" for y,rev,gp,ebitda,ni,cash,debt in [(2023,42,13.4,3.3,1.4,4.8,8),(2024,48.5,14.6,2.2,.4,3.1,11),(2025,55.2,15.5,.5,-1.3,1.6,14)]]
    body += ["\n## Key risks"]
    for r in rep["risks"]:
        s=r["source"]; citation=f"{s['document']} — {s['location']}" if s else "No source located"
        body.append(f"### {r['severity']}: {r['title']}\n\n{r['description']}\n\nPotential impact: {r['impact']}\n\nSource: {citation}\n\nFollow-up: {r['follow_up']}")
    body += ["\n## Missing information and follow-up", "Obtain audited FY2025 statements, current covenant calculations, customer contract and renewal detail, updated cash forecast, and post-year-end operations data.","\n## Overall assessment",rep["assessment"]]
    return Response("\n\n".join(body),media_type="text/markdown",headers={"Content-Disposition":"attachment; filename=northstar-due-diligence.md"})

app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
@app.get("/",response_class=HTMLResponse)
def index(): return FileResponse(ROOT/"static"/"index.html")
