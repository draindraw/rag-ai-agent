import os
from pathlib import Path
from openai import OpenAI
from llama_index.readers.file import PDFReader
from llama_index.core.node_parser import SentenceSplitter
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

EMBED_MODEL = "nvidia/nemotron-3.5-embed-8b:free"
EMBED_DIM = 4096

splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)


def load_and_chunk_pdf(path: str) -> list[str]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"PDF not found: {p}")
    if p.stat().st_size == 0:
        raise ValueError(f"PDF is empty (0 bytes): {p}")

    docs = PDFReader().load_data(file=p)

    chunks: list[str] = []
    for d in docs:
        text = (getattr(d, "text", None) or "").strip()
        if not text:
            continue
        for c in splitter.split_text(text):
            c = c.strip()
            if c:
                chunks.append(c)

    if not chunks:
        raise ValueError(f"No text extracted from {p.name}. It may be a scanned PDF.")
    return chunks


def embed_texts(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    texts = [t for t in texts if t and t.strip()]
    if not texts:
        raise ValueError("embed_texts called with no non-empty texts")

    vectors: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        resp = client.embeddings.create(model=EMBED_MODEL, input=batch)
        vectors.extend(item.embedding for item in resp.data)
    return vectors