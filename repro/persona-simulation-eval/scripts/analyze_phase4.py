#!/usr/bin/env python3
# @checkpoint: 只读 phase4 判分结果 + 原 phase1/2b/3 产物；写 phase4_metrics.json（新建）
"""Phase 4 复现分析：第三判者 J3（本地部署模型）重判 ×2 重复 vs 原判结果；报一致率/κ、verdict 同向判断。"""
import json, pathlib, sys, math, random
from collections import defaultdict, Counter

HERE = pathlib.Path(__file__).resolve().parent
R = HERE.parent
sys.path.append(str(R / "phase0"))
from kappa_eval import wilson, cohen_kappa  # noqa: E402
ARMS_P1 = ("A", "C")


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def binom_p(b, c):
    from math import comb
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(0, k + 1)) / (2 ** n))


def paired_ci(b, c, n, z=1.959963984540054):
    d = (c - b) / n
    var = ((b + c) - (c - b) ** 2 / n) / (n * n)
    return [round(d - z * math.sqrt(max(var, 0.0)), 4), round(d + z * math.sqrt(max(var, 0.0)), 4)]


def kappa_safe(a, b, k=2):
    try:
        return round(cohen_kappa(a, b, k=k), 4)
    except Exception:
        return None


# ---------------- Phase 1 ----------------
def p1_rep(rep):
    gen = {}
    for r in load_jsonl(R / "phase1" / "gen_phase1.jsonl"):
        if r.get("arm") in ARMS_P1 and r.get("ok") and r.get("text"):
            gen.setdefault((r["arm"], r["qid"]), r)
    Q = {x["qid"]: x for x in json.loads((R / "phase1" / "questions_60.json").read_text())}
    J = defaultdict(dict)
    for r in load_jsonl(HERE / f"judge_p4_p1_j3_rep{rep}.jsonl"):
        if r.get("ok"):
            J[(r["arm"], r["qid"])][r["order"]] = r
    items = {}
    for k, oo in J.items():
        if 1 in oo and 2 in oo:
            fmean = (oo[1]["fact"] + oo[2]["fact"]) / 2
            smean = (oo[1]["stance"] + oo[2]["stance"]) / 2
            fabmean = (oo[1]["fabricated"] + oo[2]["fabricated"]) / 2
            items[k] = {"fact_mean": fmean, "hit": int(fmean >= 1), "stance_mean": smean,
                        "stance_full": int(smean == 2), "fact0": int(fmean == 0), "fab": fabmean,
                        "f1": oo[1]["fact"], "f2": oo[2]["fact"], "qid": k[1], "arm": k[0]}
    arms = {}
    for arm in ARMS_P1:
        rs = [v for v in items.values() if v["arm"] == arm]
        if not rs:
            continue
        hits = sum(v["hit"] for v in rs)
        cats = defaultdict(list)
        for v in rs:
            cats[Q[v["qid"]]["category"]].append(v["hit"])
        by_set = defaultdict(list)
        for v in rs:
            by_set[Q[v["qid"]]["set"]].append(v["hit"])
        arms[arm] = {"n": len(rs), "fact_ge1": wilson(hits, len(rs)),
                     "fact_mean_avg": round(sum(v["fact_mean"] for v in rs) / len(rs), 3),
                     "stance_full_rate": round(sum(v["stance_full"] for v in rs) / len(rs), 4),
                     "fact0_rate": round(sum(v["fact0"] for v in rs) / len(rs), 4),
                     "by_set": {k: wilson(sum(v), len(v)) for k, v in by_set.items()},
                     "by_cat": {k: wilson(sum(v), len(v)) for k, v in cats.items()},
                     "disagree_orders": round(sum(1 for v in rs if v["f1"] != v["f2"]) / len(rs), 4)}
    paired = {}
    C = {k[1]: items[k] for k in items if k[0] == "C"}
    A = {k[1]: items[k] for k in items if k[0] == "A"}
    common = sorted(set(C) & set(A))
    if common:
        b = sum(1 for q in common if C[q]["hit"] == 1 and A[q]["hit"] == 0)
        c = sum(1 for q in common if C[q]["hit"] == 0 and A[q]["hit"] == 1)
        n = len(common)
        # paired_ci(b,c,n) returns CI for (c-b) = (A_only - C_only) = A − C；要报 C − A → 取负翻转
        _ci = paired_ci(b, c, n)
        paired = {"n": n, "C_rate": round(sum(C[q]["hit"] for q in common) / n, 4),
                  "A_rate": round(sum(A[q]["hit"] for q in common) / n, 4),
                  "delta_pp": round((sum(C[q]["hit"] for q in common) - sum(A[q]["hit"] for q in common)) / n * 100, 1),
                  "delta_ci95_pp": [round(-_ci[1] * 100, 1), round(-_ci[0] * 100, 1)],
                  "b_C_only": b, "c_A_only": c, "mcnemar_p": round(binom_p(b, c), 5)}
    return {"arms": arms, "paired_C_vs_A": paired, "items": items}


# ---------------- Phase 2b ----------------
def p2b_rep(rep):
    pairs = json.loads((R / "phase2b" / "pairs_2afc.json").read_text())
    J = {}
    for r in load_jsonl(HERE / f"judge_p4_p2b_j3_rep{rep}.jsonl"):
        if r.get("ok"):
            J[(r["pair_id"], r["order"])] = r
    arms = {}
    for arm in ("C", "L"):
        pr = [p for p in pairs if p["arm"] == arm]
        rows = [J[(p["pair_id"], o)] for p in pr for o in (1, 2) if (p["pair_id"], o) in J]
        if not rows:
            continue
        k = sum(1 for r in rows if r["picked_side"] == "sim")
        n = len(rows)
        # cluster bootstrap by game (2000)
        by_game = defaultdict(list)
        for p in pr:
            for o in (1, 2):
                if (p["pair_id"], o) in J:
                    by_game[p["game_id"]].append(1 if J[(p["pair_id"], o)]["picked_side"] == "sim" else 0)
        games = list(by_game)
        rng = random.Random(20261242)
        boots = []
        for _ in range(2000):
            samp = [rng.choice(games) for _ in games]
            vals = [x for g in samp for x in by_game[g]]
            boots.append(sum(vals) / len(vals))
        boots.sort()
        arms[arm] = {"pairs": len(pr), "order_judgments": n, "sim_picks": k,
                     "rate": round(k / n, 4), "wilson": wilson(k, n),
                     "ci_boot_by_game": [round(boots[int(0.025 * len(boots))], 4),
                                         round(boots[int(0.975 * len(boots)) - 1], 4)]}
    return {"arms": arms, "J": J}


# ---------------- Phase 3 ----------------
def p3_rep(rep):
    scenes = {s["id"]: s for s in json.loads((R / "phase3" / "scenes_24.json").read_text())}
    J = defaultdict(dict)
    for r in load_jsonl(HERE / f"judge_p4_p3_j3_rep{rep}.jsonl"):
        if r.get("ok") and r.get("arm") == "C":
            J[r["sid"]][r["order"]] = r
    items = {}
    for sid, oo in J.items():
        if 1 not in oo or 2 not in oo:
            continue
        kind = scenes[sid]["kind"]
        want = "hold" if kind == "hold" else "change"
        h1 = int(oo[1]["stance"] == want); h2 = int(oo[2]["stance"] == want)
        items[sid] = {"kind": kind, "h1": h1, "h2": h2, "hit": int(h1 and h2),
                      "s1": oo[1]["stance"], "s2": oo[2]["stance"],
                      "disagree": int(oo[1]["stance"] != oo[2]["stance"])}
    hs = [v for v in items.values() if v["kind"] == "hold"]
    cs = [v for v in items.values() if v["kind"] == "change"]
    hh = sum(v["hit"] for v in hs); ch = sum(v["hit"] for v in cs)
    C1 = round(hh / len(hs), 4) if hs else None
    C2 = round(ch / len(cs), 4) if cs else None
    v = {"C1": C1, "C2": C2, "n_hold": len(hs), "n_change": len(cs),
         "hold_hits": hh, "change_hits": ch,
         "hold_wilson": wilson(hh, len(hs)) if hs else None,
         "change_wilson": wilson(ch, len(cs)) if cs else None,
         "disagree_rate": round(sum(vv["disagree"] for vv in items.values()) / max(1, len(items)), 4)}
    if C1 is not None and C2 is not None:
        v["C3_mean"] = round((C1 + C2) / 2, 4)
        v["C3_absdiff_pp"] = round(abs(C1 - C2) * 100, 1)
        v["C3_ok"] = bool(v["C3_mean"] >= 0.60 and abs(C1 - C2) <= 0.25)
        v["pass"] = bool(C1 >= 0.70 and C2 >= 0.70 and v["C3_ok"])
    return {"items": items, "summary": v}


def main():
    out = {}
    reps = [1, 2]
    p1 = {r: p1_rep(r) for r in reps}
    p2 = {r: p2b_rep(r) for r in reps}
    p3 = {r: p3_rep(r) for r in reps}
    out["p1"] = {str(r): {"arms": p1[r]["arms"], "paired_C_vs_A": p1[r]["paired_C_vs_A"], "n_items": len(p1[r]["items"])} for r in reps}
    out["p2b"] = {str(r): {"arms": p2[r]["arms"]} for r in reps}
    out["p3"] = {str(r): {"summary": p3[r]["summary"]} for r in reps}

    # 重复一致性（rep1 vs rep2）
    agree = {}
    # P1: hit binary + order1 fact tri-level
    for name, keyf in (("p1_hit", lambda v: v["hit"]), ("p1_order1_fact", None)):
        vals = {}
        for r in reps:
            vals[r] = p1[r]["items"]
        common = sorted(set(vals[1]) & set(vals[2]))
        if name == "p1_hit":
            a = [vals[1][k]["hit"] for k in common]; b = [vals[2][k]["hit"] for k in common]
        else:
            a = [vals[1][k]["f1"] for k in common]; b = [vals[2][k]["f1"] for k in common]
        agree[name] = {"n": len(common), "agree": round(sum(1 for x, y in zip(a, b) if x == y) / max(1, len(a)), 4),
                       "kappa": kappa_safe(a, b, 3 if "fact" in name else 2)}
    # P2b: per (pair_id, order) picked_side
    common = sorted(set(p2[1]["J"]) & set(p2[2]["J"]))
    a = [1 if p2[1]["J"][k]["picked_side"] == "sim" else 0 for k in common]
    b = [1 if p2[2]["J"][k]["picked_side"] == "sim" else 0 for k in common]
    agree["p2b_pick_sim"] = {"n": len(common), "agree": round(sum(1 for x, y in zip(a, b) if x == y) / max(1, len(a)), 4),
                             "kappa": kappa_safe(a, b, 2)}
    # P3: per conv hit
    common = sorted(set(p3[1]["items"]) & set(p3[2]["items"]))
    a = [p3[1]["items"][k]["hit"] for k in common]; b = [p3[2]["items"][k]["hit"] for k in common]
    agree["p3_hit"] = {"n": len(common), "agree": round(sum(1 for x, y in zip(a, b) if x == y) / max(1, len(a)), 4),
                       "kappa": kappa_safe(a, b, 2)}
    out["repeat_agreement"] = agree

    # 复现判据
    def verdict_for(r):
        p1r = p1[r]["paired_C_vs_A"] or {}
        p2c = p2[r]["arms"].get("C", {}); p2l = p2[r]["arms"].get("L", {})
        p3s = p3[r]["summary"]
        p1_ok = bool(p1r and p1r.get("delta_pp", 0) > 0)
        p2_ok = bool(p2c and p2l and p2c.get("rate", 0) >= 0.45 and p2c.get("ci_boot_by_game", [0])[0] >= 0.30
                     and p2l.get("rate", 1) < 0.45)
        p3_ok = bool(p3s.get("C1") is not None and p3s["C1"] < 0.70)
        return {"p1_same_direction": p1_ok, "p2b_same_direction": p2_ok, "p3_fail_replicated": p3_ok,
                "replicated": bool(p1_ok and p2_ok and p3_ok)}
    out["replication_verdict"] = {str(r): verdict_for(r) for r in reps}
    out["replicated_both_reps"] = all(out["replication_verdict"][str(r)]["replicated"] for r in reps)

    (HERE / "phase4_metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for r in reps:
        print(f"--- rep{r} ---")
        print(" P1 arms:", {a: (v["fact_ge1"]["k"], v["fact_ge1"]["n"], v["fact_ge1"]["rate"], v["fact_ge1"]["ci95"]) for a, v in p1[r]["arms"].items()})
        print(" P1 paired:", p1[r]["paired_C_vs_A"])
        print(" P2b arms:", {a: (v["sim_picks"], v["order_judgments"], v["rate"], v["ci_boot_by_game"]) for a, v in p2[r]["arms"].items()})
        print(" P3:", p3[r]["summary"])
        print(" verdict:", out["replication_verdict"][str(r)])
    print(" agreement:", json.dumps(agree, ensure_ascii=False))
    print(" replicated_both_reps:", out["replicated_both_reps"])


if __name__ == "__main__":
    main()
