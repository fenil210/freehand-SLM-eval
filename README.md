# Freehand SLM eval

Can a local small language model organize a directory better with a shell
harness? This study compares Microsoft Freehand, ReAct-FC, and one-shot
assignment using the same quantized Qwen3-4B checkpoint on a CPU. Two
non-model implementations from InfoOrgBench provide practical baselines.

## Results

The frozen comparison contains 19 source-disjoint InfoOrgBench packets
(7 Kubernetes Design and 12 AMI Recap), with 839 original files.

| Configuration | Mean Structure Score / 100 | Files placed |
| --- | ---: | ---: |
| Restricted Freehand + Qwen3-4B | 0.00 | 0 / 839 |
| ReAct-FC + Qwen3-4B | 13.77 | 236 / 839 |
| One-shot assignments + Qwen3-4B | 8.95 | 839 / 839 |
| Silhouette clustering | 45.49 | 839 / 839 |
| Fixed-cut clustering | 22.74 | 839 / 839 |

Silhouette clustering scored higher than every model configuration on all 19
packets. Freehand trailed ReAct-FC by 13.77 points on average (95% stratified
packet bootstrap interval: −19.43 to −8.17). The interval describes the sampled
packets, not other domains or checkpoints. The one-shot arm moved every file
but often produced a poor hierarchy.

A scripted positive control passed the same Freehand write path and grader on
both development packets. A separate filename-label probe did not restore a
write on the Design packet, despite exposing all 36 filenames. The labeled
Recap run made no valid batch read, so it did not test whether labels help
there. Neither development packet is part of the table.

This is a comparison of **configurations as run**. The tools and prompts
differ, the shell is deliberately restricted, and the one-shot arm sees all
records at once. The results do not isolate command syntax or evaluate
unrestricted Freehand. The official score can partly credit relationships
among unplaced files, so it is reported alongside actual placements.

## Read or reproduce

The [published summaries](results/README.md) are usable without a model or
benchmark downloads. To check the included code and results locally:

```sh
bash scripts/check.sh
```

Use [the reproduction instructions](REPRODUCE.md) to restore pinned sources,
run the positive control or replay the frozen study. The full replay starts
one model server at a time, on loopback, with no hosted model calls.

| Path | Contents |
| --- | --- |
| [phase1/infoorg](phase1/infoorg) | Frozen protocols, packet list, benchmark fingerprints, runners and audits |
| [phase1/setup/qwen4-pin.tsv](phase1/setup/qwen4-pin.tsv) | GGUF revision, SHA-256 and byte size |
| [results](results) | Packet-level scores, coverage, timing and diagnostics |
| [figures](figures) | Render the comparative charts from the exported summaries |
| [scripts](scripts) | Verify, bootstrap and reproduce |

No benchmark texts, model weights, or raw episode logs are committed.
See [third-party notices](THIRD_PARTY.md) for the pinned sources and licenses.

## Why correct retries were not enough

In the follow-up, a precise denial message restored both live listing retries
without changing permissions. Neither live condition moved any files. A separate
reply audit also distinguished correct commands written as text from native
tool calls. See [the recovery and execution results](results/follow-up/README.md)
for counts, limits and runnable protocols.
