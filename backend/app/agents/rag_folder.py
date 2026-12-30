"""Simple file-based RAG folder: drop text/markdown/csv/json files in and search them."""
import math
import re
from pathlib import Path

RAG_DIR = Path(__file__).resolve().parents[2] / "data" / "rag_folder"
ALLOWED_EXTENSIONS = {".txt", ".md", ".csv", ".json"}
STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "what", "when", "where", "which", "who",
    "how", "about", "into", "over", "also", "more", "than", "then", "them", "they",
    "their", "there", "been", "being", "will", "would", "could", "should", "can",
}


def ensure_rag_dir() -> Path:
    RAG_DIR.mkdir(parents=True, exist_ok=True)
    return RAG_DIR


def _safe_filename(filename: str) -> str:
    """Prevent path traversal and restrict to plain safe names."""
    name = Path(filename).name.strip()
    name = re.sub(r"[^a-zA-Z0-9._-]", "_", name)
    if not name or name.startswith("."):
        raise ValueError("Invalid filename")
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}")
    return name


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def _chunk_text(text: str, max_words: int = 120, overlap: int = 20) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    step = max(1, max_words - overlap)
    for start in range(0, len(words), step):
        piece = " ".join(words[start : start + max_words]).strip()
        if piece:
            chunks.append(piece)
        if start + max_words >= len(words):
            break
    return chunks


def save_document(filename: str, content: str) -> dict:
    """Save a text document into the RAG folder and return its metadata."""
    ensure_rag_dir()
    safe_name = _safe_filename(filename)
    path = RAG_DIR / safe_name
    path.write_text(content, encoding="utf-8")
    chunks = _chunk_text(content)
    return {
        "filename": safe_name,
        "size_bytes": path.stat().st_size,
        "chunk_count": len(chunks),
    }


def list_documents() -> list[dict]:
    """List every indexed file currently inside the RAG folder."""
    ensure_rag_dir()
    items = []
    for path in sorted(RAG_DIR.iterdir()):
        if path.is_file() and path.suffix.lower() in ALLOWED_EXTENSIONS:
            text = path.read_text(encoding="utf-8", errors="replace")
            items.append(
                {
                    "filename": path.name,
                    "size_bytes": path.stat().st_size,
                    "chunk_count": len(_chunk_text(text)),
                }
            )
    return items


def delete_document(filename: str) -> bool:
    """Delete a file from the RAG folder safely."""
    ensure_rag_dir()
    safe_name = _safe_filename(filename)
    path = RAG_DIR / safe_name
    if not path.exists():
        return False
    path.unlink()
    return True


def search_documents(query: str, top_k: int = 4) -> list[dict]:
    """Rank chunks across the RAG folder using simple TF-IDF-like keyword scoring."""
    ensure_rag_dir()
    q_tokens = _tokenize(query)
    if not q_tokens:
        return []

    all_chunks = []
    for path in sorted(RAG_DIR.iterdir()):
        if not (path.is_file() and path.suffix.lower() in ALLOWED_EXTENSIONS):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for idx, chunk in enumerate(_chunk_text(text)):
            tokens = _tokenize(chunk)
            if tokens:
                all_chunks.append((path.name, idx, chunk, tokens))

    if not all_chunks:
        return []

    # Document frequency for IDF weighting
    num_docs = len(all_chunks)
    df: dict[str, int] = {}
    for _, _, _, tokens in all_chunks:
        for word in set(tokens):
            df[word] = df.get(word, 0) + 1

    scored = []
    for fname, idx, chunk, tokens in all_chunks:
        score = 0.0
        token_counts: dict[str, int] = {}
        for word in tokens:
            token_counts[word] = token_counts.get(word, 0) + 1
        for qw in set(q_tokens):
            tf = token_counts.get(qw, 0)
            if tf > 0:
                idf = math.log(1 + num_docs / (1 + df.get(qw, 0)))
                score += tf * idf
        if score > 0:
            scored.append(
                {
                    "citation_key": "",
                    "filename": fname,
                    "chunk_index": idx,
                    "score": round(score, 3),
                    "excerpt": chunk,
                }
            )

    scored.sort(key=lambda item: item["score"], reverse=True)
    top = scored[: max(1, top_k)]
    for i, item in enumerate(top, start=1):
        item["citation_key"] = f"R{i}"
    return top
