"""Optional UI for the running AutoDiag service."""
import base64
import json
import urllib.request
import streamlit as st

st.set_page_config(page_title="AutoDiag AI",layout="wide")
st.title("AutoDiag AI")
st.caption("Read-only synthetic training. Do not upload confidential material.")
token = st.sidebar.text_input("Private token after # in server URL",type="password")


def api(route,data=None):
    req = urllib.request.Request("http://127.0.0.1:8765/"+route,
        json.dumps(data).encode() if data else None,
        {"Authorization":"Bearer "+token,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as r:
        return json.load(r)


v = st.sidebar.selectbox("Vehicle",["ICE","EV"])
a = dict(vehicle=v,demo=st.sidebar.checkbox("Use demo",True))
if not a["demo"]:
    for key in ("can","dbc","uds"):
        f = st.sidebar.file_uploader(key.upper(),key=key+v)
        if f:
            a[key] = f.getvalue().decode("utf-8-sig")
pdf = st.sidebar.file_uploader("Applicable training manual",type="pdf",key=v)
if pdf:
    a["pdf"] = base64.b64encode(pdf.getvalue()).decode()
a["code"] = st.text_input("DTC",key="code"+v)
a["question"] = st.text_input("Manual question",key="q"+v)
a["provider"] = st.selectbox("Provider",["offline","openai","gemini"])
st.caption("Cloud mode sends your question and matched synthetic excerpts to the chosen provider.")
a["approve"] = st.checkbox("Approve evidence request",key="approve"+v)
try:
    if st.button("Analyze"):
        st.session_state["case"] = api("analyze",a)
    if st.sidebar.button("Load most recent"):
        rows = api("history")
        if rows:
            st.session_state["case"] = rows[0]
    if "case" in st.session_state:
        r = st.session_state["case"]
        st.header(r["vehicle"]+" / "+r["code"])
        for w in r["warnings"]:
            st.warning(w)
        st.write(r["answer"],r["next"])
        for name in sorted({p[1] for p in r["signals"]}):
            st.line_chart({"seconds":[p[0] for p in r["signals"] if p[1]==name],
                            name:[p[2] for p in r["signals"] if p[1]==name]},x="seconds",y=name)
        st.json(r)
        st.download_button("Download case",json.dumps(r,indent=2),"case.json")
except Exception:
    st.error("Check the API, private token, optional dependencies and input files.")
