"""API. Only date, score and level are stored, never submitted content."""
import json, os
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Response
from fpdf import FPDF
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine
from .engine import analyze

db = create_engine(os.getenv("DATABASE_URL", "sqlite:///internshield.db"))
meta = MetaData()
history = Table("history", meta, Column("id",Integer,primary_key=True), Column("at",String(40)),
                Column("score",Integer), Column("level",String(10)))
meta.create_all(db)
app = FastAPI(title="InternShield")

class Offer(BaseModel):
    text: str = Field("", max_length=10000)
    url: str = Field("", max_length=500)
    sender: str = Field("", max_length=200)
    company_domain: str = Field("", max_length=200)

    @model_validator(mode="after")
    def something(self):
        if not (self.text.strip() or self.url.strip() or self.sender.strip()):
            raise ValueError("Provide text, a URL or a sender.")
        return self

def run(offer):
    try:
        return analyze(**offer.model_dump())
    except ValueError as e:
        raise HTTPException(422, str(e))

@app.post("/analyze")
def analyze_offer(offer: Offer):
    result = run(offer)
    with db.begin() as c:
        c.execute(history.insert().values(at=datetime.now(timezone.utc).isoformat(),
                  score=result["score"], level=result["level"]))
    return result

@app.get("/history")
def get_history():
    with db.connect() as c:
        return [dict(r._mapping) for r in c.execute(history.select().order_by(history.c.id.desc()).limit(100))]

@app.delete("/history")
def clear_history():
    with db.begin() as c:
        c.execute(history.delete())
    return {"deleted": True}

@app.post("/report")
def report(offer: Offer):
    r = run(offer)
    pdf = FPDF()
    pdf.add_page()
    def line(s, size=11):
        pdf.set_font("Helvetica", size=size)
        pdf.multi_cell(0, 6, s.encode("latin-1","replace").decode("latin-1"), new_x="LMARGIN", new_y="NEXT")
    line("InternShield report", 16)
    line(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC - score {r['score']}/100 ({r['level']} concern)")
    line(r["disclaimer"])
    for f in r["findings"]:
        line(f"[{f['severity']}] {f['reason']} Evidence: {f['evidence']}")
    for n in r["notes"]:
        line(n)
    line("Recommendation: verify on the company's official website; never pay or share bank data to apply.")
    line("Submitted information:\n" + json.dumps(offer.model_dump(), ensure_ascii=False, indent=1), 9)
    return Response(bytes(pdf.output()), media_type="application/pdf")
