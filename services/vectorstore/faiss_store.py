"""
services/vectorstore/faiss_store.py

FAISS vector store abstraction for CareerVerse.

Embedding priority:
  1. Ollama embeddings  (local, free — nomic-embed-text or mxbai-embed-large)
  2. Gemini embeddings  (cloud fallback — models/embedding-001)

Public interface:
    load_vectorstore()              -> FAISS | None
    create_vectorstore(docs)        -> FAISS
    search_documents(query, k=5)    -> list[dict]
    is_index_available()            -> bool
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from core.config import settings
from core.logging import get_logger

if TYPE_CHECKING:
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document

logger = get_logger(__name__)

# Ollama embedding models to try in order (smallest → most capable)
_OLLAMA_EMBED_MODELS = ["nomic-embed-text", "mxbai-embed-large", "all-minilm"]


def _get_ollama_embeddings():
    """Build Ollama embeddings, trying each embed model until one is available.

    Returns:
        An OllamaEmbeddings instance if any model is available.

    Raises:
        RuntimeError: If Ollama server is unreachable or no embed model is pulled.
    """
    import httpx
    from langchain_ollama import OllamaEmbeddings

    # Verify server is reachable and get available models
    try:
        resp = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3.0)
        resp.raise_for_status()
        available = [m.get("name", "").split(":")[0].lower() for m in resp.json().get("models", [])]
    except Exception as exc:
        raise RuntimeError(f"Ollama server unreachable: {exc}") from exc

    # Try each embedding model
    for model in _OLLAMA_EMBED_MODELS:
        if model.lower() in available:
            logger.info("ollama_embeddings_selected", extra={"model": model})
            return OllamaEmbeddings(
                model=model,
                base_url=settings.ollama_base_url,
            )

    # Also accept the main LLM model as embeddings (llama3.2 supports it)
    main_model = settings.ollama_model.lower()
    if main_model in available:
        logger.info("ollama_embeddings_selected", extra={"model": main_model})
        return OllamaEmbeddings(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
        )

    raise RuntimeError(
        f"No Ollama embedding model found. Pull one with:\n"
        f"  ollama pull nomic-embed-text\n"
        f"Available models: {available}"
    )


def _get_gemini_embeddings():
    """Build Gemini embeddings as cloud fallback.

    Returns:
        A GoogleGenerativeAIEmbeddings instance.

    Raises:
        RuntimeError: If GEMINI_API_KEY is not configured.
    """
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    if not settings.gemini_api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Cannot use Gemini embeddings as fallback."
        )

    logger.info("gemini_embeddings_selected", extra={"model": "models/embedding-001"})
    return GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=settings.gemini_api_key,
    )


def get_embeddings():
    """Return the best available embedding model (Ollama → Gemini).

    Tries Ollama first. Falls back to Gemini if Ollama is unavailable.
    Raises a clear error if both are unavailable.

    Returns:
        An embeddings instance compatible with LangChain FAISS.

    Raises:
        RuntimeError: If neither Ollama nor Gemini embeddings are available.
    """
    ollama_error = None
    try:
        return _get_ollama_embeddings()
    except Exception as exc:
        ollama_error = str(exc)
        logger.warning(
            "ollama_embeddings_unavailable",
            extra={"error": ollama_error, "fallback": "Gemini"},
        )

    try:
        return _get_gemini_embeddings()
    except Exception as exc:
        raise RuntimeError(
            f"No embedding provider available.\n"
            f"  Ollama: {ollama_error}\n"
            f"  Gemini: {exc}\n\n"
            f"Fix options:\n"
            f"  1. Start Ollama and run: ollama pull nomic-embed-text\n"
            f"  2. Set GEMINI_API_KEY in your .env file"
        ) from exc


def is_index_available() -> bool:
    """Check whether a persisted FAISS index exists on disk.

    Returns:
        True if both index.faiss and index.pkl exist in the configured directory.
    """
    index_dir = settings.faiss_index_dir
    return (
        os.path.isfile(os.path.join(index_dir, "index.faiss"))
        and os.path.isfile(os.path.join(index_dir, "index.pkl"))
    )


def load_vectorstore() -> "FAISS | None":
    """Load the persisted FAISS index from disk.

    Returns:
        A loaded FAISS vector store, or None if the index does not exist.
    """
    if not is_index_available():
        logger.warning(
            "faiss_index_not_found",
            extra={"index_dir": settings.faiss_index_dir},
        )
        return None

    from langchain_community.vectorstores import FAISS

    try:
        embeddings = get_embeddings()
        store = FAISS.load_local(
            settings.faiss_index_dir,
            embeddings,
            allow_dangerous_deserialization=True,
        )
        logger.info(
            "faiss_index_loaded",
            extra={"index_dir": settings.faiss_index_dir},
        )
        return store
    except Exception as exc:
        logger.error("faiss_load_failed", extra={"error": str(exc)})
        return None


def create_vectorstore(documents: list["Document"]) -> "FAISS":
    """Create a new FAISS index from documents and persist it to disk.

    Args:
        documents: LangChain Document objects to embed and index.

    Returns:
        The created FAISS vector store.

    Raises:
        RuntimeError: If embedding or index creation fails.
    """
    from langchain_community.vectorstores import FAISS

    if not documents:
        raise ValueError("Cannot create FAISS index from empty document list.")

    embeddings = get_embeddings()
    store = FAISS.from_documents(documents, embeddings)

    os.makedirs(settings.faiss_index_dir, exist_ok=True)
    store.save_local(settings.faiss_index_dir)

    logger.info(
        "faiss_index_created",
        extra={
            "index_dir": settings.faiss_index_dir,
            "document_count": len(documents),
        },
    )
    return store


def search_documents(query: str, k: int = 5) -> list[dict]:
    """Search the FAISS index for documents similar to *query*.

    Loads the index on every call (stateless — no module-level cache so
    the index can be rebuilt between calls without restarting the server).

    Args:
        query: The search query string.
        k: Maximum number of results to return.

    Returns:
        A list of resource dicts with title, type, url, and content keys.
        Returns [] if the index is unavailable or search fails.
    """
    store = load_vectorstore()
    if store is None:
        return []

    try:
        docs = store.similarity_search(query, k=k)
        return [
            {
                "title":   doc.metadata.get("title",   doc.page_content[:60]),
                "type":    doc.metadata.get("type",    "Resource"),
                "url":     doc.metadata.get("url",     ""),
                "content": doc.page_content,
            }
            for doc in docs
        ]
    except Exception as exc:
        logger.warning("faiss_search_failed", extra={"error": str(exc)})
        return []
