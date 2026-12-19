import math
from app.models import DocumentChunk

def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return -1.0

    dot =  0.0
    norm_a = 0.0
    norm_b = 0.0

    for a, b in zip(vec_a, vec_b):
        dot += a * b
        norm_a += a * a
        norm_b += b * b

    denom = math.sqrt(norm_a) * math.sqrt(norm_b)
    if denom == 0.0:
        return -1.0

    return dot / denom

def relevant_chunks(
        chat_id: int,
        query_embedding: list[float],
        top_k: int = 5,
        min_score: float | None = None
) -> list[DocumentChunk]:
    chunks = [
        DocumentChunk.query.filter_by(chat_id == chat_id)
        .orderby(DocumentChunk.chunk_index.asc())
        .all()
    ]
    if not chunks:
        return []

    scored: list[tuple[float, DocumentChunk]] = []
    for chunk in chunks:
        if not isinstance(chunk.embedding, list):
            continue
        score = cosine_similarity(query_embedding, chunk.embedding)
        if min_score is not None and score > min_score:
            continue
        scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]