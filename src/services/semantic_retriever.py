from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


@lru_cache(maxsize=1)
def get_section_embeddings(sections: tuple[str, ...]):
    return _get_model().encode(sections)


def _keyword_retrieve(query: str, knowledge_base: str, top_k: int = 2) -> List[str]:
    """Fallback: simple word-overlap search when semantic search finds nothing."""
    sections = knowledge_base.split("\n\n")
    query_words = set(query.lower().split())

    scored = []
    for section in sections:
        section_words = set(section.lower().split())
        score = len(query_words & section_words)
        if score > 0:
            scored.append((score, section))

    scored.sort(reverse=True, key=lambda item: item[0])
    return [section for _, section in scored[:top_k]]


def semantic_retrieve(
    query: str,
    knowledge_base: str,
    top_k: int = 2,
    threshold: float | None = 0.3,
    use_fallback: bool = True,
) -> List[str]:
    sections = tuple(knowledge_base.split("\n\n"))

    query_embedding = _get_model().encode([query])
    section_embeddings = get_section_embeddings(sections)

    similarities = cosine_similarity(
        query_embedding,
        section_embeddings,
    )[0]

    ranked_indices = similarities.argsort()[::-1]

    relevant_sections = [
        sections[index]
        for index in ranked_indices[:top_k]
        if threshold is None or similarities[index] >= threshold
    ]

    # Keyword fallback: if semantic found nothing, try word overlap
    if not relevant_sections and use_fallback:
        relevant_sections = _keyword_retrieve(query, knowledge_base, top_k=top_k)

    return relevant_sections
