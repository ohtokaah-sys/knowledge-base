#!/usr/bin/env python3
"""MRR@5 evaluation harness for the semantic-chunking issue.

Reproduces the evaluation described in the companion issue:
  1. load a stratified query set (exact / paraphrase / implied / distractor)
  2. embed each query, retrieve top-k from a FAISS index (flat, cosine)
  3. optionally rerank with an LLM judge
  4. dual-annotate the top-5 with two LLM graders (conservative / lenient)
  5. compute MRR@5 per category + overall, plus weighted-Kappa agreement

Zero project-specific paths or credentials: everything comes from CLI args
or env vars. Swap in your own index / queries / grader to reproduce the
reported numbers on your data.

Usage:
    python eval_runner.py \
        --index chunks.index --ids chunks.ids.json --metadata chunks.meta.json \
        --queries queries.txt --out results.jsonl

Env: EMBED_API_KEY (embedding), GRADER_API_KEY + GRADER_BASE_URL (LLM grader)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

import numpy as np


# ── Query loading ──────────────────────────────────────────────────────────
def load_queries(path: str) -> List[Dict]:
    """Load a stratified query file. Supports two formats:

    Format A (dual-pipe):
        精确匹配||vectordb_pipeline.py chunk_file 函数怎么写的

    Format B (header + single-pipe):
        ## 精确匹配
        1|vectordb_pipeline.py chunk_file 函数怎么写的

    Returns [{'qid', 'query', 'cat'}] with cat in
    {精确匹配, 同义改写, 隐含意图, 干扰查询, other}.
    """
    qs: List[Dict] = []
    cur_cat = "other"
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            cur_cat = line[3:].strip()
            continue
        if "||" in line:
            cat, _, query = line.partition("||")
            qs.append({"qid": str(len(qs) + 1), "query": query, "cat": cat})
        elif "|" in line:
            qid, _, query = line.partition("|")
            qs.append({"qid": qid, "query": query, "cat": cur_cat})
        else:
            qs.append({"qid": str(len(qs) + 1), "query": line, "cat": cur_cat})
    return qs


# ── FAISS retrieval ────────────────────────────────────────────────────────
def load_index(index_path: str, ids_path: str, meta_path: str):
    import faiss
    idx = faiss.read_index(index_path)
    ids = json.load(open(ids_path, encoding="utf-8"))
    meta = json.load(open(meta_path, encoding="utf-8"))
    return idx, ids, meta


def retrieve(idx, ids, qvec: np.ndarray, k: int = 20) -> List[int]:
    """Top-k retrieval. Thread-safe wrapper around faiss.search (faiss/OpenBLAS
    is NOT safe for concurrent search from multiple threads — serialize it)."""
    scores, positions = idx.search(np.asarray([qvec], dtype=np.float32), k)
    return [ids[p] for p in positions[0]]


# ── Embedding adapter (pluggable) ──────────────────────────────────────────
def make_embed_fn(model: str, api_key: str, base_url: str, batch: int = 10):
    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url=base_url)
    import time
    import random

    def _embed(texts: List[str]) -> List[List[float]]:
        texts = [t[:30_000] for t in texts]
        out: List[List[float]] = []
        for i in range(0, len(texts), batch):
            for attempt in range(5):
                try:
                    r = client.embeddings.create(
                        model=model, input=texts[i : i + batch], encoding_format="float"
                    )
                    out.extend(d.embedding for d in r.data)
                    break
                except Exception as e:  # rate-limit backoff
                    if "429" in str(e) or "quota" in str(e).lower() or "rate" in str(e).lower():
                        time.sleep(2**attempt + random.random() * 2)
                        continue
                    raise
        return out

    return _embed


# ── LLM grader (rerank + dual annotation) ──────────────────────────────────
RERANK_PROMPT = """Query: {query}

Below are {n} candidate documents. Rank them by relevance to the query
(most relevant first). Output ONLY the candidate indices one per line in
descending relevance order. Example:
2
0
4
1
3
"""

GRADER_CONSERVATIVE = """You are grader A (conservative). Your scoring style:
- Strict: only clearly relevant documents get high scores
- Prefer low scores over inflated ones
- Judge strictly by the rubric, do not guess intent
- When in doubt, prefer 2 over 3, and 0 over 1

Scoring rubric (0/1/2/3):
3 = highly relevant / direct hit
2 = relevant
1 = marginally relevant
0 = completely irrelevant"""

GRADER_LENIENT = """You are grader B (lenient). Your scoring style:
- Generous: documents with potential value can score
- If a document might help the user, give it a higher score
- When in doubt, prefer 1 over 0, and 3 over 2
- Consider that the user may benefit from partial matches

Scoring rubric (0/1/2/3):
3 = highly relevant / direct hit
2 = relevant
1 = marginally relevant
0 = completely irrelevant"""

ANNOT_PROMPT = """Query: {query}

Candidate documents (index: text):
{items}

Rate EACH candidate 0-3 for relevance to the query.
Output ONLY JSON: {{"scores": [0,1,2,3,0]}}"""


def make_grader(api_key: str, base_url: str):
    from openai import OpenAI
    return OpenAI(api_key=api_key, base_url=base_url)


def rerank(client, query: str, texts: List[str], model: str) -> List[int]:
    """Return indices of top-5 candidates after LLM reranking."""
    prompt = RERANK_PROMPT.format(query=query, n=len(texts))
    items = "\n".join(f"{j}: {t[:200]}" for j, t in enumerate(texts))
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt + "\n\n" + items}],
        max_tokens=200,
    )
    order = [int(x) for x in re.findall(r"\d+", r.choices[0].message.content)]
    return [o for o in order[:5] if o < len(texts)]


def annotate(client, query: str, texts: List[str], model: str, system: str) -> List[int]:
    ap = ANNOT_PROMPT.format(
        query=query, items="\n".join(f"{j}: {t[:200]}" for j, t in enumerate(texts))
    )
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": ap}],
        max_tokens=100,
        response_format={"type": "json_object"},
    )
    m = re.search(r"\[[0-9, ]+\]", r.choices[0].message.content)
    return [max(0, min(3, int(x))) for x in m.group(0).strip("[]").split(",")] if m else [0] * len(texts)


# ── Metrics ────────────────────────────────────────────────────────────────
def mrr_at5(scores: List[int], thr: int = 2) -> float:
    """MRR@5: 1/rank of first candidate scoring >= thr; 0 if none."""
    for rank, s in enumerate(scores, 1):
        if s >= thr:
            return 1.0 / rank
    return 0.0


def weighted_kappa(a: List[int], b: List[int]) -> float:
    """Linear-weighted Cohen's kappa, 4-point scale (0..3)."""
    n = 4
    a = [max(0, min(3, x)) for x in a]
    b = [max(0, min(3, x)) for x in b]
    conf = [[0] * n for _ in range(n)]
    for x, y in zip(a, b):
        conf[x][y] += 1
    total = len(a)
    if total == 0:
        return 0.0
    po = sum(conf[i][i] for i in range(n)) / total
    row = [sum(r) for r in conf]
    col = [sum(conf[i][j] for i in range(n)) for j in range(n)]
    pe = sum(row[i] * col[i] for i in range(n)) / (total * total)
    return (po - pe) / (1 - pe) if pe != 1 else 0.0


# ── Main ───────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(description="MRR@5 eval harness")
    ap.add_argument("--index", required=True, help="FAISS index file")
    ap.add_argument("--ids", required=True, help="JSON list of chunk ids aligned with index")
    ap.add_argument("--metadata", required=True, help="JSON dict id -> text")
    ap.add_argument("--queries", required=True, help="query file (see load_queries)")
    ap.add_argument("--out", default="results.jsonl")
    ap.add_argument("--model", default="text-embedding-v4")
    ap.add_argument("--base-url", default="https://dashscope.aliyuncs.com/compatible-mode/v1")
    ap.add_argument("--grader-model", default="deepseek-chat")
    ap.add_argument("--grader-base-url", default="https://api.deepseek.com")
    ap.add_argument("--topk", type=int, default=20)
    ap.add_argument("--rerank", action="store_true", help="LLM rerank before annotation")
    args = ap.parse_args()

    embed_api_key = os.environ.get("EMBED_API_KEY")
    grader_api_key = os.environ.get("GRADER_API_KEY")
    if not embed_api_key or not grader_api_key:
        sys.exit("error: EMBED_API_KEY and GRADER_API_KEY env vars required")

    qs = load_queries(args.queries)
    idx, ids, meta = load_index(args.index, args.ids, args.metadata)
    embed_fn = make_embed_fn(args.model, embed_api_key, args.base_url)
    grader = make_grader(grader_api_key, args.grader_base_url)

    results = []
    scores_a_all: List[int] = []
    scores_b_all: List[int] = []
    for q in qs:
        qvec = embed_fn([q["query"]])[0]
        hit_ids = retrieve(idx, ids, np.asarray(qvec, dtype=np.float32), k=args.topk)
        texts = [meta[i] for i in hit_ids]
        if args.rerank and len(texts) >= 5:
            order = rerank(grader, q["query"], texts, args.grader_model)
            top_texts = [texts[o] for o in order]
        else:
            top_texts = texts[:5]
        if len(top_texts) < 5:
            top_texts = top_texts + ["(no more candidates)"] * (5 - len(top_texts))
        sa = annotate(grader, q["query"], top_texts, args.grader_model, GRADER_CONSERVATIVE)
        sb = annotate(grader, q["query"], top_texts, args.grader_model, GRADER_LENIENT)
        scores_a_all += sa
        scores_b_all += sb
        results.append({"qid": q["qid"], "query": q["query"], "cat": q["cat"],
                        "top5": [t[:200] for t in top_texts], "scores_a": sa, "scores_b": sb})
        print(f'{q["qid"]}: {q["cat"]} mrr={mrr_at5(sa):.3f}')

    with open(args.out, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Summary
    cats = ["精确匹配", "同义改写", "隐含意图", "干扰查询"]
    print("\n=== MRR@5 by category (grader A) ===")
    for c in cats:
        group = [r for r in results if r["cat"] == c]
        if not group:
            continue
        m = np.mean([mrr_at5(r["scores_a"]) for r in group])
        print(f"  {c}: n={len(group)} MRR@5={m:.4f}")
    overall = np.mean([mrr_at5(r["scores_a"]) for r in results])
    print(f"  Overall: n={len(results)} MRR@5={overall:.4f}")
    print(f"  Weighted Kappa (A vs B): {weighted_kappa(scores_a_all, scores_b_all):.4f}")
    print(f"  Results -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
