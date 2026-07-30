"""
tests/test_faiss.py

Unit and integration tests for the FAISS vector store pipeline.

Tests cover:
  - Index creation from documents
  - Index loading from disk
  - Document retrieval / similarity search
  - Embedding provider fallback (Ollama → Gemini)
  - FAISS availability guard in the learning path agent
  - search_resources() graceful degradation
"""

from __future__ import annotations

import os
import tempfile
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from langchain_core.documents import Document


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_documents():
    """A small set of Documents that cover multiple skills and roles."""
    return [
        Document(
            page_content="Skill: Python\nRole: Software Engineer\nCategory: Programming Language\nLevel: Beginner\nDescription: High-level general-purpose language.",
            metadata={"title": "Python", "type": "Skill", "role": "Software Engineer", "url": "https://docs.python.org/3/"},
        ),
        Document(
            page_content="Resource: Python Official Documentation\nType: Documentation\nSkill: Python\nURL: https://docs.python.org/3/",
            metadata={"title": "Python Official Documentation", "type": "Documentation", "skill": "Python", "url": "https://docs.python.org/3/"},
        ),
        Document(
            page_content="Skill: React\nRole: Frontend Developer\nCategory: Frontend Framework\nLevel: Intermediate\nDescription: Component-based UI library.",
            metadata={"title": "React", "type": "Skill", "role": "Frontend Developer", "url": "https://react.dev/"},
        ),
        Document(
            page_content="Skill: Machine Learning\nRole: AI Engineer\nCategory: AI/ML\nLevel: Intermediate\nDescription: Supervised and unsupervised learning algorithms.",
            metadata={"title": "Machine Learning", "type": "Skill", "role": "AI Engineer", "url": "https://scikit-learn.org/"},
        ),
        Document(
            page_content="Skill: FastAPI\nRole: Backend Developer\nCategory: Backend Framework\nLevel: Intermediate\nDescription: Modern async Python web framework.",
            metadata={"title": "FastAPI", "type": "Skill", "role": "Backend Developer", "url": "https://fastapi.tiangolo.com/"},
        ),
    ]


@pytest.fixture
def mock_embeddings():
    """Fake embeddings that return deterministic vectors without calling any API."""
    embeddings = MagicMock()
    # embed_documents returns a list of float vectors (one per doc)
    embeddings.embed_documents = MagicMock(
        side_effect=lambda texts: [[float(i) * 0.1] * 384 for i in range(len(texts))]
    )
    # embed_query returns a single float vector
    embeddings.embed_query = MagicMock(return_value=[0.1] * 384)
    return embeddings


# ── Index creation tests ───────────────────────────────────────────────────────

class TestCreateVectorstore:
    def test_creates_index_files(self, sample_documents, mock_embeddings):
        """create_vectorstore() should write index.faiss and index.pkl."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore
                store = create_vectorstore(sample_documents)

                assert store is not None
                assert os.path.isfile(os.path.join(tmpdir, "index.faiss"))
                assert os.path.isfile(os.path.join(tmpdir, "index.pkl"))

    def test_raises_on_empty_documents(self, mock_embeddings):
        """create_vectorstore() should raise ValueError for empty input."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore
                with pytest.raises(ValueError, match="empty document list"):
                    create_vectorstore([])

    def test_document_count_matches(self, sample_documents, mock_embeddings):
        """The created store should contain all provided documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore
                store = create_vectorstore(sample_documents)

                # FAISS index size equals number of embedded documents
                assert store.index.ntotal == len(sample_documents)


# ── Index loading tests ────────────────────────────────────────────────────────

class TestLoadVectorstore:
    def test_returns_none_when_index_missing(self):
        """load_vectorstore() should return None when no index exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import load_vectorstore
                result = load_vectorstore()
                assert result is None

    def test_loads_existing_index(self, sample_documents, mock_embeddings):
        """load_vectorstore() should return a FAISS store when index exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore, load_vectorstore

                # Build index first
                create_vectorstore(sample_documents)

                # Now load it
                store = load_vectorstore()
                assert store is not None
                assert store.index.ntotal == len(sample_documents)


# ── is_index_available tests ───────────────────────────────────────────────────

class TestIsIndexAvailable:
    def test_false_when_directory_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import is_index_available
                assert is_index_available() is False

    def test_false_when_only_faiss_file_exists(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            open(os.path.join(tmpdir, "index.faiss"), "w").close()
            with patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import is_index_available
                assert is_index_available() is False

    def test_true_when_both_files_exist(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            open(os.path.join(tmpdir, "index.faiss"), "w").close()
            open(os.path.join(tmpdir, "index.pkl"),   "w").close()
            with patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import is_index_available
                assert is_index_available() is True


# ── Document retrieval tests ───────────────────────────────────────────────────

class TestSearchDocuments:
    def test_returns_empty_when_index_missing(self):
        """search_documents() should return [] when no index exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import search_documents
                results = search_documents("Python programming", k=3)
                assert results == []

    def test_returns_results_from_index(self, sample_documents, mock_embeddings):
        """search_documents() should return dicts with title, type, url, content."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore, search_documents

                create_vectorstore(sample_documents)
                results = search_documents("Python programming", k=3)

                assert isinstance(results, list)
                assert len(results) <= 3
                for r in results:
                    assert "title"   in r
                    assert "type"    in r
                    assert "url"     in r
                    assert "content" in r

    def test_respects_k_limit(self, sample_documents, mock_embeddings):
        """search_documents() should return at most k results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("services.vectorstore.faiss_store.get_embeddings", return_value=mock_embeddings), \
                 patch("services.vectorstore.faiss_store.settings") as mock_settings:
                mock_settings.faiss_index_dir = tmpdir

                from services.vectorstore.faiss_store import create_vectorstore, search_documents

                create_vectorstore(sample_documents)
                results = search_documents("developer skills", k=2)
                assert len(results) <= 2


# ── Embedding fallback tests ───────────────────────────────────────────────────

class TestEmbeddingFallback:
    def test_uses_ollama_when_available(self):
        """get_embeddings() should return OllamaEmbeddings when server is up."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"models": [{"name": "nomic-embed-text:latest"}]}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.get", return_value=mock_resp), \
             patch("services.vectorstore.faiss_store.settings") as mock_settings:
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.ollama_model = "llama3.2"

            from services.vectorstore.faiss_store import _get_ollama_embeddings
            embeddings = _get_ollama_embeddings()
            assert "Ollama" in type(embeddings).__name__

    def test_falls_back_to_gemini_when_ollama_down(self):
        """get_embeddings() should return Gemini embeddings when Ollama is unreachable."""
        import httpx

        with patch("httpx.get", side_effect=httpx.ConnectError("refused")), \
             patch("services.vectorstore.faiss_store.settings") as mock_settings, \
             patch("services.vectorstore.faiss_store._get_gemini_embeddings") as mock_gemini:
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.ollama_model = "llama3.2"
            mock_settings.gemini_api_key = "fake-key"
            mock_gemini.return_value = MagicMock()

            from services.vectorstore.faiss_store import get_embeddings
            result = get_embeddings()
            mock_gemini.assert_called_once()

    def test_raises_when_both_unavailable(self):
        """get_embeddings() should raise RuntimeError when both providers fail."""
        import httpx

        with patch("httpx.get", side_effect=httpx.ConnectError("refused")), \
             patch("services.vectorstore.faiss_store.settings") as mock_settings:
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.ollama_model = "llama3.2"
            mock_settings.gemini_api_key = ""  # No Gemini key

            from services.vectorstore.faiss_store import get_embeddings
            with pytest.raises(RuntimeError, match="No embedding provider available"):
                get_embeddings()


# ── search_resources() (utils.py) tests ───────────────────────────────────────

class TestSearchResources:
    def test_returns_empty_for_empty_skills(self):
        """search_resources() should return [] immediately for empty skill list."""
        from agents.learning_path.utils import search_resources
        assert search_resources([]) == []

    def test_returns_empty_when_index_missing(self):
        """search_resources() should return [] and log warning when index is absent."""
        with patch("agents.learning_path.utils.is_index_available", return_value=False):
            from agents.learning_path.utils import search_resources
            result = search_resources(["Python", "React"])
            assert result == []

    def test_delegates_to_search_documents(self):
        """search_resources() should call search_documents with joined skill query."""
        mock_results = [{"title": "Python Docs", "type": "Documentation", "url": "https://docs.python.org/3/", "content": "..."}]

        with patch("agents.learning_path.utils.is_index_available", return_value=True), \
             patch("agents.learning_path.utils.search_documents", return_value=mock_results) as mock_search:
            from agents.learning_path.utils import search_resources
            result = search_resources(["Python", "FastAPI"], n_results=3)

            mock_search.assert_called_once_with("Python, FastAPI", k=3)
            assert result == mock_results


# ── Knowledge base guard in service.py ────────────────────────────────────────

class TestKnowledgeBaseGuard:
    def test_check_kb_node_sets_empty_resources_when_missing(self):
        """_check_knowledge_base node should set retrieved_resources=[] when index absent."""
        from agents.learning_path.schemas import LearningPathRequest
        from agents.learning_path.service import _check_knowledge_base

        request = LearningPathRequest(
            user_id=1,
            career_goal="Backend Developer",
            current_skills=["Python"],
            missing_skills=["FastAPI", "Docker"],
        )
        state = {
            "request": request,
            "retrieved_resources": [],
            "raw_response": "",
            "roadmap": {},
            "error": None,
        }

        with patch("agents.learning_path.service.is_knowledge_base_ready", return_value=False):
            result = _check_knowledge_base(state)

        # Should NOT set an error — agent continues with LLM's built-in knowledge
        assert result["error"] is None
        assert result["retrieved_resources"] == []

    def test_check_kb_node_passes_through_when_ready(self):
        """_check_knowledge_base node should leave state unchanged when index exists."""
        from agents.learning_path.schemas import LearningPathRequest
        from agents.learning_path.service import _check_knowledge_base

        request = LearningPathRequest(
            user_id=1,
            career_goal="Backend Developer",
            current_skills=["Python"],
            missing_skills=["FastAPI"],
        )
        state = {
            "request": request,
            "retrieved_resources": [],
            "raw_response": "",
            "roadmap": {},
            "error": None,
        }

        with patch("agents.learning_path.service.is_knowledge_base_ready", return_value=True):
            result = _check_knowledge_base(state)

        assert result["error"] is None
        assert result == state


# ── Build script smoke test ────────────────────────────────────────────────────

class TestBuildScript:
    def test_load_documents_from_knowledge_base(self):
        """load_documents() should parse career_knowledge.json without errors."""
        import json
        import os

        data_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data", "career_knowledge.json"
        )
        if not os.path.isfile(data_path):
            pytest.skip("data/career_knowledge.json not found")

        # Import the builder function directly
        import sys
        scripts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)

        from build_faiss_index import load_documents
        docs = load_documents(data_path)

        assert len(docs) > 0
        # Every document must have page_content and metadata
        for doc in docs:
            assert doc.page_content
            assert isinstance(doc.metadata, dict)
            assert "title" in doc.metadata

    def test_split_documents_reduces_chunk_size(self):
        """split_documents() should produce chunks no larger than chunk_size."""
        import sys, os
        scripts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)

        from build_faiss_index import split_documents

        long_doc = Document(
            page_content="A" * 2000,
            metadata={"title": "Long Doc", "type": "Test"},
        )
        chunks = split_documents([long_doc], chunk_size=300, chunk_overlap=30)

        assert len(chunks) > 1
        for chunk in chunks:
            assert len(chunk.page_content) <= 350  # allow slight overlap buffer
