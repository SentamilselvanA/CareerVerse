"""
agents/learning_path/utils.py

FAISS-backed resource retrieval for the Learning Path Planner.

Delegates all vector store operations to services/vectorstore/faiss_store.py.

Public interface:
    search_resources(skills, n_results) -> list[dict]
    is_knowledge_base_ready()           -> bool
    KNOWLEDGE_BASE_MISSING_MSG          -> str  (constant for error messages)
"""

from __future__ import annotations

from core.logging import get_logger
from services.vectorstore.faiss_store import is_index_available, search_documents

logger = get_logger(__name__)

# Shown to the user when the FAISS index has not been built yet
KNOWLEDGE_BASE_MISSING_MSG = (
    "Knowledge base not initialized. "
    "Run: python scripts/build_faiss_index.py"
)


def is_knowledge_base_ready() -> bool:
    """Return True if the FAISS index exists and is ready to query.

    Returns:
        True if both index.faiss and index.pkl are present on disk.
    """
    return is_index_available()


def search_resources(skills: list[str], n_results: int = 5) -> list[dict]:
    """Search the FAISS knowledge base for resources matching *skills*.

    Gracefully returns [] on any failure so the agent always continues
    with the LLM's built-in knowledge even when the index is unavailable.

    Args:
        skills: List of skill names to search for.
        n_results: Maximum number of results to return.

    Returns:
        A list of resource dicts with title, type, url, and content keys.
    """
    if not skills:
        return []

    if not is_knowledge_base_ready():
        logger.warning(
            "faiss_index_not_found",
            extra={"hint": "Run python scripts/build_faiss_index.py"},
        )
        return []

    query = ", ".join(skills)
    results = search_documents(query, k=n_results)
    logger.info("faiss_retrieved", extra={"count": len(results)})
    return results
