import asyncio
import json
import os
import time
from pathlib import Path

import inngest
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="RAG Ingest PDF", page_icon="📄", layout="centered")


@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=False)


def save_uploaded_pdf(file) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = uploads_dir / file.name
    file_path.write_bytes(file.getbuffer())
    return file_path


async def send_rag_ingest_event(pdf_path: Path) -> None:
    client = get_inngest_client()
    await client.send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


st.title("Upload a PDF to Ingest")
uploaded = st.file_uploader("Choose a PDF", type=["pdf"], accept_multiple_files=False)

if "ingested_keys" not in st.session_state:
    st.session_state["ingested_keys"] = set()

if uploaded is not None:
    file_key = f"{uploaded.name}:{uploaded.size}"
    if file_key not in st.session_state["ingested_keys"]:
        with st.spinner("Uploading and triggering ingestion..."):
            path = save_uploaded_pdf(uploaded)
            asyncio.run(send_rag_ingest_event(path))
            time.sleep(0.3)
        st.session_state["ingested_keys"].add(file_key)
        st.success(f"Triggered ingestion for: {uploaded.name}")
    else:
        st.info(f"{uploaded.name} was already sent for ingestion.")

st.divider()
st.title("Ask a question about your PDFs")


async def send_rag_query_event(question: str, top_k: int) -> str:
    client = get_inngest_client()
    result = await client.send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={"question": question, "top_k": top_k},
        )
    )
    return result[0]


def _inngest_api_base() -> str:
    return os.getenv("INNGEST_API_BASE", "http://127.0.0.1:8288/v1")


def fetch_runs(event_id: str) -> list[dict]:
    url = f"{_inngest_api_base()}/events/{event_id}/runs"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json().get("data", [])


def _maybe_json(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    return value


def extract_output(run: dict) -> dict:
    """Handle output being a JSON string or wrapped in another key."""
    out = _maybe_json(run.get("output"))
    if isinstance(out, dict) and "answer" not in out:
        for key in ("data", "output", "result"):
            inner = _maybe_json(out.get(key))
            if isinstance(inner, dict) and "answer" in inner:
                return inner
    if isinstance(out, dict):
        return out
    if isinstance(out, str) and out.strip():
        return {"answer": out}
    return {}


def wait_for_run_output(event_id: str, timeout_s: float = 180.0, poll_interval_s: float = 0.7):
    start = time.time()
    last_run = None
    while True:
        runs = fetch_runs(event_id)
        if runs:
            run = runs[0]
            last_run = run
            status = str(run.get("status", "")).lower()
            if status in ("failed", "cancelled"):
                raise RuntimeError(f"Function run {run.get('status')}. Check http://localhost:8288 for details.")
            if status in ("completed", "succeeded", "success", "finished"):
                out = extract_output(run)
                if out:  # output can lag slightly behind the status
                    return out, run
        if time.time() - start > timeout_s:
            raise TimeoutError(f"Timed out waiting for run output. Last run: {last_run}")
        time.sleep(poll_interval_s)


with st.form("rag_query_form"):
    question = st.text_input("Your question")
    top_k = st.number_input("How many chunks to retrieve", min_value=1, max_value=20, value=5, step=1)
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    try:
        with st.spinner("Sending event and generating answer..."):
            event_id = asyncio.run(send_rag_query_event(question.strip(), int(top_k)))
            output, raw_run = wait_for_run_output(event_id)

        answer = output.get("answer", "")
        sources = output.get("sources", [])

        st.subheader("Answer")
        st.write(answer or "(No answer)")
        if sources:
            st.caption("Sources")
            for s in sources:
                st.write(f"- {s}")

        with st.expander("Debug: raw run from Inngest"):
            st.json(raw_run)
    except Exception as e:
        st.error(f"Query failed: {e}")