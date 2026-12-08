from pathlib import Path

from src.services.knowledge_base import load_knowledge_base
from src.services.semantic_retriever import semantic_retrieve
from src.services.llm import generate_response


# Resolve FAQ path relative to this file so it works from any working directory
KB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "faq.txt"


def answer_question(question: str) -> str:
    knowledge_base = load_knowledge_base(str(KB_PATH))

    relevant_sections = semantic_retrieve(
        question,
        knowledge_base,
    )

    if not relevant_sections:
        return "I don't have enough information to answer that."

    context = "\n\n".join(relevant_sections)

    try:
        return generate_response(
            question,
            context,
        )
    except Exception:
        return "I'm sorry, I'm having trouble generating a response right now. Please try again later."