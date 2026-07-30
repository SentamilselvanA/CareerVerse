#!/usr/bin/env python3
"""
scripts/build_faiss_index.py

Standalone script to build the CareerVerse FAISS knowledge base.

Usage:
    python scripts/build_faiss_index.py
    python scripts/build_faiss_index.py --data data/career_knowledge.json
    python scripts/build_faiss_index.py --data data/career_knowledge.json --chunk-size 400

What it does:
    1. Loads career knowledge from data/career_knowledge.json
    2. Converts each skill + resource into a LangChain Document
    3. Splits long documents with RecursiveCharacterTextSplitter
    4. Generates embeddings (Ollama → Gemini fallback)
    5. Saves FAISS index to ./faiss_index/index.faiss + index.pkl

After running this script, the learning path agent will retrieve
relevant resources from the knowledge base before calling the LLM.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

# ── Make sure the project root is on sys.path ──────────────────────────────────
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.config import settings
from core.logging import get_logger
from services.vectorstore.faiss_store import create_vectorstore, get_embeddings

logger = get_logger(__name__)


# ── Document builders ──────────────────────────────────────────────────────────

def _build_skill_document(skill: dict, role_name: str) -> Document:
    """Convert a skill dict into a LangChain Document.

    The page_content is a rich text description that will be embedded.
    Metadata carries structured fields for retrieval display.
    """
    resources_text = "\n".join(
        f"  - [{r.get('type', 'Resource')}] {r.get('title', '')} — {r.get('url', '')}"
        for r in skill.get("resources", [])
    )

    content = (
        f"Skill: {skill['name']}\n"
        f"Role: {role_name}\n"
        f"Category: {skill.get('category', '')}\n"
        f"Level: {skill.get('level', '')}\n"
        f"Description: {skill.get('description', '')}\n"
        f"Learning Resources:\n{resources_text}"
    )

    return Document(
        page_content=content,
        metadata={
            "title":    skill["name"],
            "type":     skill.get("category", "Skill"),
            "role":     role_name,
            "level":    skill.get("level", ""),
            "url":      skill.get("resources", [{}])[0].get("url", "") if skill.get("resources") else "",
            "source":   "career_knowledge",
        },
    )


def _build_resource_documents(skill: dict, role_name: str) -> list[Document]:
    """Create one Document per resource entry in a skill."""
    docs = []
    for resource in skill.get("resources", []):
        content = (
            f"Resource: {resource.get('title', '')}\n"
            f"Type: {resource.get('type', '')}\n"
            f"Skill: {skill['name']}\n"
            f"Role: {role_name}\n"
            f"Level: {skill.get('level', '')}\n"
            f"URL: {resource.get('url', '')}\n"
            f"Description: {skill.get('description', '')}"
        )
        docs.append(Document(
            page_content=content,
            metadata={
                "title":  resource.get("title", ""),
                "type":   resource.get("type", "Resource"),
                "skill":  skill["name"],
                "role":   role_name,
                "url":    resource.get("url", ""),
                "source": "career_knowledge",
            },
        ))
    return docs


def _build_certification_document(cert: dict) -> Document:
    """Convert a certification dict into a Document."""
    content = (
        f"Certification: {cert['name']}\n"
        f"Provider: {cert.get('provider', '')}\n"
        f"Level: {cert.get('level', '')}\n"
        f"URL: {cert.get('url', '')}"
    )
    return Document(
        page_content=content,
        metadata={
            "title":  cert["name"],
            "type":   "Certification",
            "url":    cert.get("url", ""),
            "source": "career_knowledge",
        },
    )


def _build_platform_document(platform: dict) -> Document:
    """Convert a learning platform dict into a Document."""
    content = (
        f"Learning Platform: {platform['name']}\n"
        f"Type: {platform.get('type', '')}\n"
        f"URL: {platform.get('url', '')}"
    )
    return Document(
        page_content=content,
        metadata={
            "title":  platform["name"],
            "type":   platform.get("type", "Platform"),
            "url":    platform.get("url", ""),
            "source": "career_knowledge",
        },
    )


# ── Main loader ────────────────────────────────────────────────────────────────

def load_documents(data_path: str) -> list[Document]:
    """Load career_knowledge.json and convert everything into Documents.

    Args:
        data_path: Path to the JSON knowledge base file.

    Returns:
        A flat list of LangChain Documents ready for embedding.
    """
    print(f"\n📂 Loading knowledge base from: {data_path}")

    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)

    documents: list[Document] = []

    # Roles → skills → resources
    for role in data.get("roles", []):
        role_name = role["role"]
        print(f"   ✓ Processing role: {role_name} ({len(role.get('skills', []))} skills)")

        for skill in role.get("skills", []):
            # One document per skill (rich description)
            documents.append(_build_skill_document(skill, role_name))
            # One document per resource (for fine-grained retrieval)
            documents.extend(_build_resource_documents(skill, role_name))

    # Certifications
    for cert in data.get("certifications", []):
        documents.append(_build_certification_document(cert))

    # Learning platforms
    for platform in data.get("learning_platforms", []):
        documents.append(_build_platform_document(platform))

    print(f"\n   Total raw documents: {len(documents)}")
    return documents


def split_documents(documents: list[Document], chunk_size: int, chunk_overlap: int) -> list[Document]:
    """Split long documents into smaller chunks for better retrieval.

    Args:
        documents: Raw documents to split.
        chunk_size: Maximum characters per chunk.
        chunk_overlap: Overlap between consecutive chunks.

    Returns:
        Split documents with metadata preserved.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    split = splitter.split_documents(documents)
    print(f"   After splitting: {len(split)} chunks (chunk_size={chunk_size}, overlap={chunk_overlap})")
    return split


# ── Entry point ────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the CareerVerse FAISS knowledge base index."
    )
    parser.add_argument(
        "--data",
        default="data/career_knowledge.json",
        help="Path to career_knowledge.json (default: data/career_knowledge.json)",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Text chunk size for splitting (default: 500)",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=50,
        help="Chunk overlap for splitting (default: 50)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output directory for FAISS index (default: from settings.faiss_index_dir)",
    )
    args = parser.parse_args()

    # Override output dir if specified
    if args.output:
        settings.faiss_index_dir = args.output

    print("\n" + "=" * 55)
    print("  CareerVerse — FAISS Knowledge Base Builder")
    print("=" * 55)
    print(f"  Output directory : {settings.faiss_index_dir}")
    print(f"  Chunk size       : {args.chunk_size}")
    print(f"  Chunk overlap    : {args.chunk_overlap}")

    # ── Step 1: Verify data file ───────────────────────────────────────────────
    data_path = os.path.join(_ROOT, args.data) if not os.path.isabs(args.data) else args.data
    if not os.path.isfile(data_path):
        print(f"\n❌ Data file not found: {data_path}")
        sys.exit(1)

    # ── Step 2: Load documents ─────────────────────────────────────────────────
    documents = load_documents(data_path)

    # ── Step 3: Split documents ────────────────────────────────────────────────
    print("\n✂️  Splitting documents...")
    chunks = split_documents(documents, args.chunk_size, args.chunk_overlap)

    # ── Step 4: Verify embedding provider ─────────────────────────────────────
    print("\n🔍 Detecting embedding provider...")
    try:
        embeddings = get_embeddings()
        provider_name = type(embeddings).__name__
        print(f"   ✓ Using: {provider_name}")
    except RuntimeError as exc:
        print(f"\n❌ No embedding provider available:\n{exc}")
        sys.exit(1)

    # ── Step 5: Build and save FAISS index ─────────────────────────────────────
    print(f"\n⚙️  Building FAISS index ({len(chunks)} chunks)...")
    print("   This may take a minute depending on your hardware...\n")

    start = time.time()
    try:
        store = create_vectorstore(chunks)
        elapsed = time.time() - start
    except Exception as exc:
        print(f"\n❌ Failed to build FAISS index: {exc}")
        sys.exit(1)

    # ── Step 6: Verify saved files ─────────────────────────────────────────────
    index_faiss = os.path.join(settings.faiss_index_dir, "index.faiss")
    index_pkl   = os.path.join(settings.faiss_index_dir, "index.pkl")

    faiss_ok = os.path.isfile(index_faiss)
    pkl_ok   = os.path.isfile(index_pkl)

    print("\n" + "=" * 55)
    print("  Build Complete")
    print("=" * 55)
    print(f"  Documents indexed : {len(chunks)}")
    print(f"  Time elapsed      : {elapsed:.1f}s")
    print(f"  index.faiss       : {'✓' if faiss_ok else '✗'} {index_faiss}")
    print(f"  index.pkl         : {'✓' if pkl_ok   else '✗'} {index_pkl}")

    if not (faiss_ok and pkl_ok):
        print("\n❌ Index files missing — something went wrong.")
        sys.exit(1)

    # ── Step 7: Quick smoke test ───────────────────────────────────────────────
    print("\n🧪 Running smoke test...")
    test_queries = ["Python programming", "React frontend", "Machine Learning"]
    for query in test_queries:
        results = store.similarity_search(query, k=2)
        titles = [r.metadata.get("title", "?") for r in results]
        print(f"   Query '{query}' → {titles}")

    print("\n✅ FAISS index built successfully!")
    print(f"   Start the API server and call POST /api/learning-path/generate\n")


if __name__ == "__main__":
    main()
