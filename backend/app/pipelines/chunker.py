import asyncio
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def chunk_text(
    text: str, chunk_size: int = 600, overlap: int = 80, encoding_name: str = "cl100k_base"
) -> list[str]:
    """Split text into overlapping token-based chunks."""
    try:
        import tiktoken
        enc = tiktoken.get_encoding(encoding_name)
    except Exception:
        # Fallback: character-based approximate chunking
        words = text.split()
        chunks = []
        step = chunk_size - overlap
        for i in range(0, len(words), step):
            chunk = " ".join(words[i : i + chunk_size])
            if chunk:
                chunks.append(chunk)
        return chunks

    tokens = enc.encode(text)
    chunks = []
    step = chunk_size - overlap

    for i in range(0, len(tokens), step):
        chunk_tokens = tokens[i : i + chunk_size]
        if len(chunk_tokens) < 10:  # Skip very short trailing chunks
            continue
        chunks.append(enc.decode(chunk_tokens))

    return chunks


async def embed_chunks(chunks: list[str], model: str = "text-embedding-3-small") -> list[list[float]]:
    """Embed a list of text chunks in batches of 64."""
    if not chunks:
        return []

    batch_size = 64
    all_embeddings = []

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        try:
            import litellm

            response = await litellm.aembedding(model=model, input=batch)
            batch_embeddings = [item["embedding"] for item in response.data]
            all_embeddings.extend(batch_embeddings)
        except Exception as e:
            logger.error(f"Embedding failed for batch {i//batch_size}: {e}")
            dim = 1536
            all_embeddings.extend([[0.0] * dim for _ in batch])

        await asyncio.sleep(0.05)  # Rate limit buffer

    return all_embeddings
