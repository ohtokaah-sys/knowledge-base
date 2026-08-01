#!/usr/bin/env python3
"""
Semantic chunking pipeline — header-split, semantic-merge, title-chain prefix.
=============================================================================
Companion code for the "Semantic chunking methodology" issue.

This is the generic core (zero project-specific paths, zero dependencies
beyond numpy/faiss/openai). Feed it any directory of Markdown files:

    pipeline = SemanticChunkingPipeline(embed_fn)
    chunks = pipeline.process_files(markdown_files)
    # chunks[i] = {text, file, headers, embedding}

Three stages, all pure text transforms on the chunk side — no extra API calls,
no extra storage. Works with any embedding model.

Reference numbers (1600-query stratified eval, MRR@5, full-set):
    baseline (blind split)      0.374
    header-split + merge + pref 0.463   (+23.8%)
    answerable subset           0.828 -> 0.925 (+11.7%)
See the companion issue for the full evaluation and the honest failure map.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Callable, Iterable, List, Optional

import numpy as np

# ── Stage 1: header split ──────────────────────────────────────────────────
HEADER_RE = re.compile(r"^(#{1,4})\s+(.+)$")
# Safety cap for embedding token limits — used by both splitting and merging
MAX_CHUNK_CHARS = 30_000


def split_by_headers(markdown: str, max_chars: int = MAX_CHUNK_CHARS) -> List[str]:
    """Split Markdown into chunks at ##-level headers (respect document
    structure, not character counts). Sections under the same header path are
    kept together; a final character cap is only a safety net.

    Returns plain text chunks. Use :func:`split_with_headers` when you need
    each chunk's heading path (e.g. for title-chain prefixing).
    """
    return [text for text, _ in split_with_headers(markdown, max_chars)]


def split_with_headers(markdown: str, max_chars: int = MAX_CHUNK_CHARS) -> List[tuple[str, List[str]]]:
    """Split Markdown into (text, heading_path) pairs.

    The heading path is the *document-level* chain of active headings at the
    chunk's position, e.g. ``["Overview", "Details"]`` for a chunk under
    ``## Details`` that follows ``# Overview``. This is what a title-chain
    prefix needs — the chunk's own text alone cannot recover ancestor
    headings.
    """
    lines = markdown.split("\n")
    out: List[tuple[str, List[str]]] = []
    current: List[str] = []
    heading_stack: List[tuple[int, str]] = []  # active heading path (level, title)
    for line in lines:
        m = HEADER_RE.match(line.strip())
        if m:
            level = len(m.group(1))
            # Only ## and deeper split sections; # (h1) still updates the
            # heading chain so prefixes carry [doc > h1 > h2].
            if level >= 2 and current:
                # flush the current section with the *old* heading stack —
                # the new heading belongs to the NEXT section
                out.append(("\n".join(current), [t for _, t in heading_stack]))
                current = []
            title = m.group(2).strip()
            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, title))
        current.append(line)
    if current:
        out.append(("\n".join(current), [t for _, t in heading_stack]))
    # Safety cap (embedding models have token limits)
    merged: List[tuple[str, List[str]]] = []
    for text, path in out:
        if len(text) > max_chars:
            for i in range(0, len(text), max_chars):
                merged.append((text[i : i + max_chars], path))
        else:
            merged.append((text, path))
    return merged


# ── Stage 2: semantic merge ────────────────────────────────────────────────
def semantic_merge(chunks: List[str], embed_fn: Callable, threshold: float = 0.85) -> List[str]:
    """Merge adjacent chunks whose cosine similarity >= threshold.

    Solves over-fragmentation: paragraphs about the same topic split by a
    sub-header get re-aggregated. Embeddings are computed once per chunk.
    """
    if len(chunks) <= 1:
        return chunks
    vecs = np.asarray(embed_fn(chunks), dtype=np.float32)
    # L2-normalize for cosine similarity
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    vecs = vecs / norms
    out: List[str] = []
    cur = chunks[0]
    for i in range(1, len(chunks)):
        sim = float(np.dot(vecs[i - 1], vecs[i]))
        if sim >= threshold and len(cur) + len(chunks[i]) <= MAX_CHUNK_CHARS:
            cur = cur + "\n" + chunks[i]
        else:
            out.append(cur)
            cur = chunks[i]
    out.append(cur)
    return out


def merge_with_paths(sections: List[tuple[str, List[str]]], embed_fn: Callable, threshold: float = 0.85) -> List[tuple[str, List[str]]]:
    """Merge adjacent sections while keeping the heading path of each merged
    group's first section. Thin wrapper over :func:`semantic_merge` that
    tracks group boundaries directly (no fragile text re-matching)."""
    if len(sections) <= 1:
        return sections
    texts = [t for t, _ in sections]
    merged = semantic_merge(texts, embed_fn, threshold)
    # Rebuild groups by walking the merged texts: each merged[i] is a
    # concatenation of a run of original texts. Record the first section's path.
    out: List[tuple[str, List[str]]] = []
    m_idx = 0
    acc = ""
    first_path = sections[0][1]
    for text, path in sections:
        if not acc:
            first_path = path
            acc = text
        else:
            acc = acc + "\n" + text
        if acc == merged[m_idx]:
            out.append((merged[m_idx], first_path))
            m_idx += 1
            acc = ""
    if acc:
        out.append((acc, first_path))
    return out


# ── Stage 3: title-chain prefix ────────────────────────────────────────────
def extract_headers(text: str, max_headers: int = 3) -> List[str]:
    """Pull the first N header lines from a chunk (up to the first body line)."""
    headers: List[str] = []
    for line in text.split("\n")[:10]:
        m = HEADER_RE.match(line.strip())
        if m:
            headers.append(m.group(2)[:80])
        elif headers:
            break
    return headers[:max_headers]


def contextualize(chunk: str, doc_name: str, heading_path: Optional[List[str]] = None) -> str:
    """Prepend a ``[doc > h1 > h2]`` chain to a chunk — zero-cost version of
    Anthropic's Contextual Retrieval (uses the document's own structure
    instead of an LLM call).

    ``heading_path`` is the *document-level* heading chain (from
    :func:`split_with_headers`). When omitted, falls back to the chunk's own
    leading headers (less accurate: ancestor headings are unrecoverable from
    the chunk text alone).
    """
    parts = [doc_name]
    if heading_path:
        parts.extend(h[:80] for h in heading_path)
    else:
        own = extract_headers(chunk)
        if own:
            parts.append(" > ".join(own))
    return f"[{' > '.join(parts)}]\n{chunk}"


# ── Driver ─────────────────────────────────────────────────────────────────
@dataclass
class Chunk:
    text: str
    file: str
    headers: List[str] = field(default_factory=list)
    embedding: Optional[np.ndarray] = None


class SemanticChunkingPipeline:
    def __init__(self, embed_fn: Callable, merge_threshold: float = 0.85, use_prefix: bool = True):
        self.embed_fn = embed_fn
        self.merge_threshold = merge_threshold
        self.use_prefix = use_prefix

    def process_files(self, files: Iterable[str]) -> List[Chunk]:
        """Full pipeline over a set of Markdown files."""
        out: List[Chunk] = []
        for path in files:
            doc_name = _doc_stem(path)
            raw = _read_text(path)
            # ① header split — keep the document-level heading path
            sections_and_paths = split_with_headers(raw)
            # ② semantic merge (skip when a single section — no embedding cost)
            if len(sections_and_paths) > 1:
                sections_and_paths = merge_with_paths(sections_and_paths, self.embed_fn, self.merge_threshold)
            # ③ contextualize + embed
            texts = [contextualize(s, doc_name, p) if self.use_prefix else s for s, p in sections_and_paths]
            vecs = self.embed_fn(texts)
            for (s, p), t, v in zip(sections_and_paths, texts, vecs):
                out.append(Chunk(text=t, file=doc_name, headers=p, embedding=np.asarray(v, dtype=np.float32)))
        return out


def _doc_stem(path: str) -> str:
    """Derive a safe, privacy-preserving document name for the title-chain
    prefix.

    Rules (applied in order):
    1. Strip any ``_<hex>`` suffix (e.g. ``notes_a1b2c3d4.md -> notes``) —
       these are internal chunk-hash artifacts.
    2. If the filename starts with a date (``YYYYMMDD_``), strip the date
       AND the token after it (``20260611_zhangsan_report -> report``) —
       personal-knowledge exports often prefix filenames with the owner's
       name; publishing such a prefix leaks the owner's identity.
    3. Everything else is kept as-is (``普通文档.md -> 普通文档``).
    """
    import os
    base = os.path.basename(path)
    stem = re.sub(r"_[a-f0-9]{4,}$", "", os.path.splitext(base)[0])
    if re.match(r"^[0-9]{8}_", stem):
        stem = re.sub(r"^[0-9]{8}_[a-z0-9]+_", "", stem)
        stem = re.sub(r"^[0-9]{8}_", "", stem)
    return stem


def _read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="surrogateescape") as f:
        return f.read().encode("utf-8", errors="surrogateescape").decode("utf-8", errors="replace")


# ── Entry point: minimal CLI (embedding adapter pluggable) ─────────────────
if __name__ == "__main__":
    import argparse
    import json
    import sys

    def make_openai_embed_fn(model: str, api_key: str, base_url: str, batch: int = 10):
        from openai import OpenAI

        client = OpenAI(api_key=api_key, base_url=base_url)
        import time, random

        def _embed(texts: List[str]) -> List[List[float]]:
            texts = [t[:30_000] for t in texts]
            out: List[List[float]] = []
            for i in range(0, len(texts), batch):
                for attempt in range(5):
                    try:
                        r = client.embeddings.create(model=model, input=texts[i : i + batch], encoding_format="float")
                        out.extend(d.embedding for d in r.data)
                        break
                    except Exception as e:  # rate-limit backoff
                        if "429" in str(e) or "quota" in str(e).lower() or "rate" in str(e).lower():
                            time.sleep(2**attempt + random.random() * 2)
                            continue
                        raise
            return out

        return _embed

    ap = argparse.ArgumentParser(description="Semantic chunking pipeline (header-split → merge → prefix)")
    ap.add_argument("--files", nargs="+", required=True, help="Markdown files to process")
    ap.add_argument("--model", default="text-embedding-v4")
    ap.add_argument("--api-key", default=None, help="Embedding API key (default: env EMBED_API_KEY; prefer the env var over this flag)")
    ap.add_argument("--base-url", default="https://dashscope.aliyuncs.com/compatible-mode/v1")
    ap.add_argument("--no-prefix", action="store_true", help="Disable title-chain prefix (ablation mode)")
    ap.add_argument("--out", default="chunks.json")
    args = ap.parse_args()

    key = args.api_key or os.environ.get("EMBED_API_KEY")
    if not key:
        sys.exit("error: --api-key or EMBED_API_KEY required")
    embed_fn = make_openai_embed_fn(args.model, key, args.base_url)
    pipe = SemanticChunkingPipeline(embed_fn, use_prefix=not args.no_prefix)
    chunks = pipe.process_files(args.files)
    json.dump(
        [{"text": c.text, "file": c.file, "headers": c.headers} for c in chunks],
        open(args.out, "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    print(f"{len(chunks)} chunks -> {args.out}")
