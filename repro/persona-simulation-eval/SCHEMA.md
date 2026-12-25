# SCHEMA (redacted)

## judge_*.jsonl (one judgment per line)
{"bid":"<id>","arm":"<A|B|C|L>","order":1|2,"ok":true,
 "fact":0|1|2,"stance":0|1|2|"hold"|"change"|"unclear","fabricated":0|1,
 "raw":"<redacted>","elapsed":0.0,"error":"","ts":"<date>"}

## phase4_metrics.json (top level)

> Scope: this file contains **Phase 4 only** — the third judge J3 re-judging three blocks, two repeats each.
> Phase 1/2b/3 original judge aggregates (e.g. Phase 1 J1: C 48/60 vs A 43/60, +8.3pp, p=0.227) are **not**
> included here. `p1` below is the Phase 4 re-judging of the Phase 1 question set, not the original Phase 1 block.
> Repetition keys are strings: `p1["1"]` / `p1["2"]` (there is **no** `p1.rep1` key).

- p1["1"].arms.<arm>.fact_ge1 = {k,n,rate,ci95}; .by_set.{truth,control}; .by_cat.<category>; .stance_full_rate; .fact0_rate; .n; .fact_mean_avg; .disagree_orders
- p1["1"].paired_C_vs_A = {n,C_rate,A_rate,delta_pp,delta_ci95_pp,b_C_only,c_A_only,mcnemar_p}
- p2b["1"].arms.<C|L> = {pairs,order_judgments,sim_picks,rate,wilson,ci_boot_by_game}
- p3["1"].summary = {C1,C2,n_hold,n_change,hold_hits,change_hits,hold_wilson,change_wilson,C3_mean,C3_absdiff_pp,C3_ok,pass,disagree_rate}
- repeat_agreement.<name> = {n,agree,kappa}   (names: p1_hit, p1_order1_fact, p2b_pick_sim, p3_hit)
- replication_verdict.<"1"|"2"> = {p1_same_direction,p2b_same_direction,p3_fail_replicated,replicated}
- replicated_both_reps: bool

## Aggregate-only verification (no private corpus needed)

    python3 scripts/analyze_phase4.py --from-aggregates

Recomputes/checks the Phase 4 aggregates in this JSON (rates, Wilson CIs, paired delta/CI/McNemar, verdicts);
exits 0 when all checks pass. The default (full analysis) mode needs the private run directory and exits 2 with a
SKIP message when `phase0/kappa_eval.py` is absent.
