# Live replay of listing error feedback, two diagnostic packets

Compare generic and precise listing-denial feedback in two known packets,
Design/mini-005 and Recap/mini-025. These are the earliest frozen packets
in each family with the target rejected listing action and are reused only
for mechanism diagnosis. Do not update the frozen held-out scores.

In both arms, use the actual pinned Freehand runtime, the Qwen3-4B GGUF,
its original prompt with the same file-only allowlist, public input
and original score. The only operational change is that, when exactly
`ls inbox/*.txt` is rejected, the hook returns either generic retry
wording or a one-command valid correction, using the corresponding
messages from the controlled next-turn study; permission never changes.
Other denials are byte-identical to the original guard. Use the exact
same model-visible on-disk path per packet, by archiving each fresh arm
under a separate results-only path after scoring. Alternate arm order.

Manipulation check: exact target denial observed before trajectories
diverge, eligible retry next, accepted evidence reads. Report accepted
move/copy counts (no new copy capability), exact bytes, moved originals,
official Structure Score, latency, and stop reason. Denial-free or
pre-denial-divergent pairs are unexposed or not controlled. A useful
action recovery without physical or semantic benefit does not count as
a task-level rescue. One result per arm, no selective retries. The setup
retains original 32 turns, 470 seconds after readiness and 1,600 output
tokens per request. Current guard prohibits arbitrary shell.
