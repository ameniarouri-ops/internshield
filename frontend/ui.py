import os
import httpx
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")

def call(method, path, **kw):
    """Call the API and stop the page with a message on failure."""
    try:
        r = httpx.request(method, API + path, timeout=20, **kw)
    except httpx.HTTPError:
        st.error("The API is not reachable. Start it first.")
        st.stop()
    if r.is_error:
        st.error(r.json().get("detail", "Request failed"))
        st.stop()
    return r

st.set_page_config(page_title="InternShield", page_icon="🛡️")
st.title("🛡️ InternShield")
st.warning("Never paste passwords, bank details or identity documents.")
tab_check, tab_history = st.tabs(["Check an offer", "History"])
with tab_history:
    if st.button("Delete history"):
        call("DELETE", "/history")
    history_box = st.empty()
with tab_check:
    offer = dict(text=st.text_area("Offer or recruiter message", max_chars=10000, height=200),
                 url=st.text_input("Link (optional)"), sender=st.text_input("Sender email (optional)"),
                 company_domain=st.text_input("Official company domain (optional)"))
    if st.button("Analyse", type="primary"):
        res = call("POST", "/analyze", json=offer).json()
        st.metric("Concern score", f"{res['score']}/100")
        st.progress(res["score"] / 100, text=f"{res['level']} concern")
        for f in res["findings"]:
            st.write(f"**{f['severity'].upper()}** · {f['reason']}")
            st.code(f["evidence"], language=None)
        for n in res["notes"]:
            st.info(n)
        st.caption(res["disclaimer"])
        st.download_button("Download PDF", call("POST", "/report", json=offer).content, "internshield.pdf")
rows = call("GET", "/history").json()
if rows:
    history_box.dataframe(rows, hide_index=True)
else:
    history_box.write("No analyses yet.")
