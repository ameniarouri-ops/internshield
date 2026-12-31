"""Transparent rule-based risk engine. Scores are indicators, not verdicts."""
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit
import httpx

# (id, severity, points, regex, explanation)
RULES = [
 ("payment","high",45,r"(application|registration|training|processing) fees?|pay (a )?(deposit|fee)|send (us )?money|frais (d'inscription|de dossier|de formation)","Mentions paying to apply or start."),
 ("banking","high",40,r"bank(ing)? (details|login|password|account number)|credit card|\bcvv\b|one[- ]time (code|password)","Refers to banking data or codes."),
 ("identity","medium",20,r"(copy|scan|photo) of your (passport|id card|national id)","Requests identity documents early."),
 ("salary","medium",15,r"(earn|salary|gain)[^.\n]{0,30}(per day|a day|daily)|guaranteed (income|salary|job)","Unusually strong pay or job promise."),
 ("urgency","low",10,r"\b(urgent(ly)?|act now|immediately|limited slots?|within 24 hours)\b","Pressure to act quickly."),
 ("channel","medium",15,r"\b(telegram|whatsapp)\b","Moves contact to a personal messaging app."),
]
FREE_MAIL = {"gmail.com","yahoo.com","outlook.com","hotmail.com","proton.me"}
NEGATION = re.compile(r"\b(no|never|not|without|aucuns?|sans)\b[^.!?\n]{0,30}$", re.I)

def finding(id, severity, points, reason, evidence):
    return dict(id=id, severity=severity, points=points, reason=reason, evidence=evidence)

def text_findings(text):
    out = []
    for id, sev, pts, pattern, why in RULES:
        for m in re.finditer(pattern, text, re.I):
            if not NEGATION.search(text[:m.start()]):
                out.append(finding(id, sev, pts, why, m.group(0)))
                break
    return out

def domain_of(url):
    """Return the host of an http(s) URL; the URL itself is never fetched."""
    p = urlsplit(url.strip())
    host = (p.hostname or "").lower()
    if p.scheme not in ("http","https") or not re.fullmatch(r"([a-z0-9-]{1,63}\.)+[a-z][a-z0-9-]{1,62}", host):
        raise ValueError("Enter a public http(s) URL with a domain name.")
    return host.removeprefix("www.")

def domain_age_days(domain):
    """Days since registration from RDAP, or None when unavailable."""
    try:
        r = httpx.get(f"https://rdap.org/domain/{domain}", timeout=5, follow_redirects=True)
        r.raise_for_status()
        for e in r.json().get("events", []):
            if e.get("eventAction") == "registration":
                d = datetime.fromisoformat(e["eventDate"].replace("Z","+00:00"))
                return (datetime.now(timezone.utc) - d).days
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None

def analyze(text="", url="", sender="", company_domain="", lookup=domain_age_days):
    """Combine all checks into a score, findings and notes."""
    found, notes = text_findings(text), []
    if url.strip():
        domain = domain_of(url)
        if url.strip().lower().startswith("http:"):
            found.append(finding("http","low",5,"Link is not encrypted.",url[:80]))
        if "xn--" in domain:
            found.append(finding("punycode","medium",15,"Encoded domain may imitate another.",domain))
        age = lookup(domain)
        if age is None:
            notes.append("Domain registration date unavailable (not a warning).")
        elif age < 180:
            found.append(finding("new_domain","medium",20,"Recently registered domain (not proof alone).",f"{domain}: {age} days"))
    if sender.strip():
        mail = sender.rsplit("@",1)[-1].strip().lower()
        company = company_domain.strip().lower()
        if mail in FREE_MAIL:
            found.append(finding("free_mail","low",10,"Recruiter uses a free email service.",mail))
        elif company and mail != company and not mail.endswith("." + company):
            found.append(finding("mismatch","medium",25,"Sender domain differs from the company domain you gave.",f"{mail} vs {company}"))
    score = min(100, sum(f["points"] for f in found))
    level = "high" if score >= 50 else "medium" if score >= 20 else "low"
    return dict(score=score, level=level, findings=found, notes=notes,
                disclaimer="Indicator only, not a fraud verdict. A low score does not prove an offer is safe.")
