# Published measurements

These compact exports retain scores, counts, timings, and statistical
diagnostics. They do not contain input text, reference trees, transcripts,
file bodies, raw model replies, or answer assignments. The code needed to
generate fresh receipts is included; the historical raw receipts are
intentionally not required to inspect these summaries.

| Export | Contents |
| --- | --- |
| [comparative-summary.json](comparative-summary.json) | Every arm's metrics for each held-out packet, task and family aggregates, paired differences |
| [comparative-packet-inputs.json](comparative-packet-inputs.json) | Packet sizes and reference shape counts, not reference membership |
| [comparative-paired-sensitivity.json](comparative-paired-sensitivity.json) | Family-balanced sensitivity and stratified packet-bootstrap intervals |
| [comparative-actions.json](comparative-actions.json) and [comparative-react-actions.json](comparative-react-actions.json) | Counts of operations and first-action timing |
| [comparative-inbox-audit.json](comparative-inbox-audit.json) | Agreed triplets by placed/inbox status; silhouette rescored at the same coverage |
| [comparative-assignment-null.json](comparative-assignment-null.json) | Post-hoc fixed-tree, fixed-coverage assignment permutation diagnostic |
| [comparative-interruption-audit.json](comparative-interruption-audit.json) | Completed-prefix agreement after four infrastructure interruptions |
| [native-write-positive-control.json](native-write-positive-control.json) | Scripted end-to-end write check, not model performance |
| [batching-dev-summary.json](batching-dev-summary.json) | Separate development-only filename-label probe |

Structure Score is stored on the 0–1 scale. The primary statistical unit
is a packet. Packet wall times are end-to-end within each local model arm;
baselines report preparation and placement before grading. Neither should
be compared as an estimate of production serving cost. RSS refers to the
model-server process, not the entire process tree.

The conditional assignment-null diagnostic holds inbox membership and
occupied paths fixed and permutes placed IDs only. All-unplaced and
single-slot layouts give a degenerate null by construction. This analysis
does not measure general semantic quality or validate a new task domain.
