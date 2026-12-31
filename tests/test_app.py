"""All offers below are synthetic."""
import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from backend.engine import analyze, domain_of

client = TestClient(app)
ids = lambda r: {f["id"] for f in r["findings"]}

def test_normal_offer():
    assert analyze("Six-month embedded internship. Send your CV.")["score"] == 0

def test_negation_is_not_flagged():
    assert analyze("There is no application fee. We never ask for bank details.")["findings"] == []

def test_scam_signals():
    r = analyze("URGENT: pay a deposit and send your bank details on Telegram.")
    assert {"payment","banking","urgency","channel"} <= ids(r) and r["score"] == 100

def test_levels():
    assert analyze("urgent")["level"] == "low"
    assert analyze("Contact us on WhatsApp urgently")["level"] == "medium"

@pytest.mark.parametrize("url", ["ftp://a.com", "http://127.0.0.1", "http://localhost", "hello"])
def test_bad_urls(url):
    with pytest.raises(ValueError):
        domain_of(url)

def test_rdap_missing_and_new():
    assert analyze(url="https://example.com", lookup=lambda d: None)["score"] == 0
    assert "new_domain" in ids(analyze(url="https://example.com", lookup=lambda d: 10))

def test_sender_mismatch():
    assert "mismatch" in ids(analyze(sender="hr@acme-jobs.com", company_domain="acme.com"))
    assert not ids(analyze(sender="hr@mail.acme.com", company_domain="acme.com"))

def test_api_history_and_pdf():
    assert client.post("/analyze", json={}).status_code == 422
    assert client.post("/analyze", json={"text":"x"*10001}).status_code == 422
    assert client.post("/analyze", json={"text":"urgent"}).json()["score"] == 10
    assert client.get("/history").json()[0]["score"] == 10
    assert client.post("/report", json={"text":"urgent – é"}).content.startswith(b"%PDF")
    client.delete("/history")
    assert client.get("/history").json() == []
