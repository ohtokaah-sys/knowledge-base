# SCHEMA (redacted)

## judge_*.jsonl (one judgment per line)
{"bid":"<id>","arm":"<A|B|C|L>","order":1|2,"ok":true,
 "fact":0|1|2,"stance":0|1|2|"hold"|"change"|"unclear","fabricated":0|1,
 "raw":"<redacted>","elapsed":0.0,"error":"","ts":"<date>"}

## phase4_metrics.json (top level)
- p1.rep1.arms.<arm>.fact_ge1 = {k,n,rate,ci95}; .by_set.truth; .by_cat.fact; .stance_full_rate; .fact0_rate
- p1.rep1.paired_C_vs_A = {n,C_rate,A_rate,delta_pp,delta_ci95_pp,b_C_only,c_A_only,mcnemar_p}
- p2b.rep1.arms.<C|L> = {pairs,order_judgments,sim_picks,rate,wilson,ci_boot_by_game}
- p3.rep1.summary = {C1,C2,n_hold,n_change,hold_hits,change_hits,hold_wilson,change_wilson,C3_mean,C3_absdiff_pp,C3_ok,pass}
- repeat_agreement.<name> = {n,agree,kappa}
- replication_verdict.<1|2> = {p1_same_direction,p2b_same_direction,p3_fail_replicated,replicated}
- replicated_both_reps: bool
