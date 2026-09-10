#!/usr/bin/env python3
"""Paired bootstrap CIs + per-pack winner test + Kendall-tau significance for P4.

Reuses the RetrievalEngine and metrics from the standard eval, but additionally
records the *per-query reciprocal rank* for every (condition, retriever) so we can:

  1. Put a 95% confidence interval on the cross-retriever MRR margins
     (the vector-vs-hybrid "reversal"), using a PAIRED bootstrap CLUSTERED BY
     SOURCE CHUNK. The three queries generated from one chunk are not independent,
     so we resample chunks (not queries); a naive per-query bootstrap would
     understate variance on a ~0.03 margin.
  2. Test, per pack, whether the winning retriever agrees between the sighted
     and each leakage-controlled condition ("which retriever wins each pack").
  3. Attach a significance test / CI to the pack-difficulty Kendall's tau values.

Deterministic given a fixed --seed. Writes JSON to benchmark/results_p4/bootstrap_ci.json
and prints a human-readable summary. Does NOT modify any existing file.

Usage:
    ./.venv/bin/python tools/rag_eval/bootstrap_eval.py \
        --conditions sighted blind paraphrase \
        --n-boot 10000 --seed 12345
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from scipy.stats import kendalltau
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metrics import reciprocal_rank  # noqa: E402
from retrieval import RetrievalEngine  # noqa: E402

RETRIEVERS = ("bm25", "vector", "hybrid")
DATASET_FOR = {
    "sighted": "benchmark/dataset.json",
    "blind": "benchmark/dataset_blind.json",
    "paraphrase": "benchmark/dataset_paraphrase.json",
}


def collect_per_query_rr(engine, dataset_path, top_k):
    """Return list of dicts: {source_chunk, pack_id, rr: {retriever: value}}.

    source_chunk is the single-positive gold id (the chunk the query was written
    from), used as the bootstrap cluster key.
    """
    with open(dataset_path, "r", encoding="utf-8") as f:
        queries = json.load(f)["queries"]

    rows = []
    for q in tqdm(queries, desc=f"  {Path(dataset_path).name}", unit="q"):
        relevant = set(q["relevant_chunk_ids"])
        source_chunk = q["relevant_chunk_ids"][0]  # single-positive gold
        rr = {}
        for mode in RETRIEVERS:
            retrieved = engine.search(q["query"], mode=mode, top_k=top_k)
            rr[mode] = reciprocal_rank(retrieved, relevant)
        rows.append({
            "source_chunk": source_chunk,
            "pack_id": q["pack_id"],
            "rr": rr,
        })
    return rows


def micro_mrr(rows, retriever):
    return float(np.mean([r["rr"][retriever] for r in rows]))


def paired_bootstrap_margin(rows, ret_a, ret_b, n_boot, rng):
    """Bootstrap CI of micro-averaged MRR(ret_a) - MRR(ret_b), clustered by chunk.

    Resamples source chunks with replacement; each resampled chunk contributes
    all its queries. The statistic is the micro (query-level) mean difference,
    matching how the paper aggregates.
    """
    # Group query-level paired diffs by source chunk.
    by_chunk = {}
    for r in rows:
        by_chunk.setdefault(r["source_chunk"], []).append(
            r["rr"][ret_a] - r["rr"][ret_b]
        )
    chunks = list(by_chunk.keys())
    # Precompute per-chunk (sum, count) for fast micro-average under resampling.
    sums = np.array([sum(by_chunk[c]) for c in chunks], dtype=np.float64)
    counts = np.array([len(by_chunk[c]) for c in chunks], dtype=np.float64)

    point = float(sums.sum() / counts.sum())
    n = len(chunks)
    boots = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boots[b] = sums[idx].sum() / counts[idx].sum()
    lo, hi = np.percentile(boots, [2.5, 97.5])
    # Two-sided bootstrap p-value for H0: margin == 0 (proportion crossing zero).
    if point >= 0:
        p = 2.0 * float(np.mean(boots <= 0.0))
    else:
        p = 2.0 * float(np.mean(boots >= 0.0))
    p = min(1.0, p)
    return {
        "margin": point,
        "ci95": [float(lo), float(hi)],
        "p_value": p,
        "excludes_zero": bool(lo > 0 or hi < 0),
        "n_clusters": n,
    }


def per_pack_winner_agreement(rows_by_cond, cond_a, cond_b):
    """For each pack, which retriever has the highest per-pack MRR under each
    condition, and do the two conditions agree on the winner?"""
    def pack_mrr(rows):
        packs = {}
        for r in rows:
            packs.setdefault(r["pack_id"], []).append(r["rr"])
        out = {}
        for p, rrlist in packs.items():
            out[p] = {ret: float(np.mean([x[ret] for x in rrlist]))
                      for ret in RETRIEVERS}
        return out

    a = pack_mrr(rows_by_cond[cond_a])
    b = pack_mrr(rows_by_cond[cond_b])
    common = sorted(set(a) & set(b))
    agree = 0
    detail = []
    for p in common:
        wa = max(RETRIEVERS, key=lambda r: a[p][r])
        wb = max(RETRIEVERS, key=lambda r: b[p][r])
        if wa == wb:
            agree += 1
        detail.append({"pack": p, cond_a: wa, cond_b: wb, "agree": wa == wb})
    return {
        "n_packs": len(common),
        "n_agree": agree,
        "agreement_rate": agree / len(common) if common else None,
        "detail": detail,
    }


def kendall_pack_stability(rows_by_cond, cond_a, cond_b, rng, n_boot):
    """Kendall's tau between per-pack MRR rankings of cond_a vs cond_b, per
    retriever, WITH a p-value (vs tau=0) and a bootstrap CI over packs."""
    def pack_mrr_vec(rows, ret):
        packs = {}
        for r in rows:
            packs.setdefault(r["pack_id"], []).append(r["rr"][ret])
        return {p: float(np.mean(v)) for p, v in packs.items()}

    out = {}
    for ret in RETRIEVERS:
        a = pack_mrr_vec(rows_by_cond[cond_a], ret)
        b = pack_mrr_vec(rows_by_cond[cond_b], ret)
        common = sorted(set(a) & set(b))
        xa = np.array([a[p] for p in common])
        xb = np.array([b[p] for p in common])
        tau, p = kendalltau(xa, xb)
        # Bootstrap CI over packs.
        n = len(common)
        taus = np.empty(n_boot, dtype=np.float64)
        for i in range(n_boot):
            idx = rng.integers(0, n, size=n)
            t, _ = kendalltau(xa[idx], xb[idx])
            taus[i] = t if t == t else 0.0  # guard NaN on degenerate resample
        lo, hi = np.percentile(taus, [2.5, 97.5])
        out[ret] = {
            "tau": float(tau),
            "p_value": float(p),
            "ci95": [float(lo), float(hi)],
            "n_packs": n,
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditions", nargs="+", default=["sighted", "blind", "paraphrase"])
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--top-k", type=int, default=10)
    ap.add_argument("--packs", default="assets/rag/packs")
    ap.add_argument("--model", default="assets/models/minilm.onnx")
    ap.add_argument("--vocab", default="assets/models/vocab.txt")
    ap.add_argument("--out", default="benchmark/results_p4/bootstrap_ci.json")
    ap.add_argument("--limit-pack", default=None, help="smoke test: single pack id")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent.parent
    engine = RetrievalEngine(
        packs_dir=str(root / args.packs),
        model_path=str(root / args.model),
        vocab_path=str(root / args.vocab),
        vector_top_k=5, bm25_top_k=10, rrf_k=60,
    )
    # Force deterministic single-threaded inference: the default multi-threaded
    # ONNX session reorders float reductions, which perturbs near-tied cosine
    # rankings run-to-run. That noise is negligible on 5,025-query aggregates but
    # makes per-query RRs non-reproducible; pin it so the CIs are replicable.
    so = ort.SessionOptions()
    so.intra_op_num_threads = 1
    so.inter_op_num_threads = 1
    engine.session = ort.InferenceSession(str(root / args.model), sess_options=so)

    rows_by_cond = {}
    for cond in args.conditions:
        ds = root / DATASET_FOR[cond]
        rows = collect_per_query_rr(engine, ds, args.top_k)
        if args.limit_pack:
            rows = [r for r in rows if r["pack_id"] == args.limit_pack]
        rows_by_cond[cond] = rows

    rng = np.random.default_rng(args.seed)
    result = {"config": vars(args), "mrr": {}, "margins": {},
              "pack_winner": {}, "kendall_tau": {}}

    # Sanity: micro MRRs (should match benchmark/results_p4/summary.json).
    for cond, rows in rows_by_cond.items():
        result["mrr"][cond] = {ret: micro_mrr(rows, ret) for ret in RETRIEVERS}

    # Reversal margins: vector - hybrid, under each available condition.
    for cond, rows in rows_by_cond.items():
        result["margins"][cond] = paired_bootstrap_margin(
            rows, "vector", "hybrid", args.n_boot, rng)

    # Per-pack winner agreement: sighted vs each controlled condition.
    for cond in ("blind", "paraphrase"):
        if "sighted" in rows_by_cond and cond in rows_by_cond:
            result["pack_winner"][f"sighted_vs_{cond}"] = per_pack_winner_agreement(
                rows_by_cond, "sighted", cond)

    # Kendall tau pack-stability (sighted vs blind), now with p-value + CI.
    if "sighted" in rows_by_cond and "blind" in rows_by_cond:
        result["kendall_tau"]["sighted_vs_blind"] = kendall_pack_stability(
            rows_by_cond, "sighted", "blind", rng, min(args.n_boot, 5000))

    out_path = root / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # Human-readable summary.
    print("\n" + "=" * 64)
    print("  MICRO MRR (sanity vs summary.json)")
    for cond in args.conditions:
        m = result["mrr"][cond]
        print(f"  {cond:11s} bm25={m['bm25']:.4f} vector={m['vector']:.4f} hybrid={m['hybrid']:.4f}")
    print("=" * 64)
    print("  VECTOR - HYBRID margin (paired bootstrap, clustered by source chunk)")
    for cond in args.conditions:
        mm = result["margins"][cond]
        star = "  SIGNIFICANT (excludes 0)" if mm["excludes_zero"] else "  n.s. (CI spans 0)"
        print(f"  {cond:11s} margin={mm['margin']:+.4f}  95% CI [{mm['ci95'][0]:+.4f}, {mm['ci95'][1]:+.4f}]  p={mm['p_value']:.3f}{star}")
    print("=" * 64)
    for key, pw in result["pack_winner"].items():
        print(f"  Pack-winner agreement {key}: {pw['n_agree']}/{pw['n_packs']} = {pw['agreement_rate']:.2%}")
    print("=" * 64)
    if result["kendall_tau"]:
        print("  Kendall tau pack-stability (sighted vs blind) with p-value + 95% CI")
        for ret, kt in result["kendall_tau"]["sighted_vs_blind"].items():
            print(f"  {ret:7s} tau={kt['tau']:.3f}  p={kt['p_value']:.1e}  95% CI [{kt['ci95'][0]:.3f}, {kt['ci95'][1]:.3f}]  (n={kt['n_packs']})")
    print("=" * 64)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
