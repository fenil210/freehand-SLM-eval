# Locked comparative evaluation: Freehand on CPU
This protocol is frozen before held-out model calls. The assignment is the
pre-existing source-disjoint Design (7) and Recap (12) split in next_split.md.
Do not tune prompts, outputs, or budgets using these packets. Report incomplete
pairs explicitly and do not replace them with favorable packets.

Primary estimand: within-packet difference in official Structure Score
(restricted stock Freehand minus published ReAct-FC) on the same Qwen3-4B
checkpoint, source data, and resource ceilings. This is a comparison of
deployable configurations, not attribution to the shell UI alone. The upstream
ReAct-FC tools and prompts differ from Freehand and shell commands are bounded
for safety; identify every such difference in the paper. Secondary practical
comparisons: author silhouette and fixed-cut algorithms (same author scorer,
artifacts/input records, no inference), plus evidence-only fixed-cardinality
direct decoding as a separately identified stronger noninteractive model
control. The direct model sees all text at once and is not cost matched.
Design and Recap use the corresponding author criterion. No online APIs.

Both interactive configurations: 32 decision turns maximum, 470 seconds
after local server startup, 1600 max output tokens per request, identical
16384 context, CPU binary and same model, one request at a time, deterministic
sampling and cache enabled. Count actual work; do not call cumulative output
or input tokens equal. A reported deadline is an observed outcome if grading
completed; missing receipts are infrastructure failures, not zero scores.

Report score, parent/leaf agreement, placed count, integrity, elapsed time
both inclusive and with initialization identifiable, server RSS, actual model
calls and token bills, failures, and packet-level paired deltas. Include
scores for packets with zero placements. Claim no independent-record
significance; aggregate paired differences by packet, stratify by family,
and report sensitivity by family and exact sign test only under independent
packet and exchangeability assumptions. Families are not an estimate of new
domains. Deterministic stage checks all 19; run actual model arms in the frozen
order below as resource budget permits. The first four are balanced and chosen
before grades. Alternate interactive arm order on successive packets.
Design/mini-005, Recap/mini-025, Design/mini-006, Recap/mini-043,
Design/mini-048, Recap/mini-041, Design/mini-008, Recap/mini-003,
Design/mini-007, Recap/mini-030, Design/mini-009, Recap/mini-017,
Design/mini-003, Recap/mini-044, Recap/mini-005, Recap/mini-031,
Recap/mini-010, Recap/mini-037, Recap/mini-042.

First four are a balanced feasibility stage; keep all results regardless of
direction. Estimate measured runtime after the first pair for scheduling,
not for outcome-dependent stopping. After the three comparators are stable,
separate matched action-interface study (typed versus literal/alias exact
operator) from primary Freehand system results. Do not conflate diagnostics or
report an apparent causal effect from different protocol/tool access.
