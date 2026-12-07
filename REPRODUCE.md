# Reproduce the evaluation

## Platform and verification

Use Linux x86-64, Python 3.12, Bash, curl, Git, GNU coreutils, tar and
util-linux (`flock`). Full replay uses one four-thread local model at a time,
a 16,384-token context and an approximately 8 GiB CPU-only memory budget.
Allow several hours for all model arms and several gigabytes for weights and
local run outputs. No credentials are required. The local harness is for
these fixed benign fixtures only, not general shell automation.

```sh
git clone https://github.com/fenil210/freehand-SLM-eval.git
cd freehand-SLM-eval
python3.12 -m venv .venv
. .venv/bin/activate
bash scripts/check.sh
```

One can then verify the pinned Freehand runtime, guard, and official scorer
on the two scripted development packets **without downloading weights**:

```sh
bash scripts/bootstrap.sh sources
bash scripts/check.sh --with-upstream
```

This downloads the pinned Freehand archive and the upstream InfoOrgBench
sources and fixture blobs named by the manifests. Both development controls
are expected to move every file and score 1.0 without LLM calls.

## Held-out study

```sh
python -m pip install -r requirements.txt
bash scripts/bootstrap.sh all
bash scripts/reproduce.sh baselines
bash scripts/reproduce.sh heldout 4   # optional, frozen feasibility prefix
bash scripts/reproduce.sh heldout 19  # skip completed receipts, fill the rest
bash scripts/reproduce.sh summarize
```

The CPU binary and GGUF are checked with SHA-256; upstream benchmark files
are checked against Git blob IDs. The held-out and development manifests
are verified by the test command and by the respective historical model
runners. Do not manually run two episodes in parallel. Setup writes
dependencies into ignored paths. Start from a fresh checkout or preserve
the existing ignored output directories before conducting a fresh replay.
On an interrupted episode with no receipt, archive the arm directory and
its log before trying that arm again. An interruption is missing data, not
a model score of zero.

The locked [comparative protocol](phase1/infoorg/comparative-protocol.md)
and [packet list](phase1/infoorg/comparative-packets.txt) define the
sequence and comparison. The reference tree is separate from each
agent-facing workspace. Both interactive arms have the same resource
ceilings, not necessarily the same actual calls, tokens, or elapsed time.
Reruns can vary with CPU, runtime behavior, and exact working path.
A released result is not replaced by a new run.

## Separate development control

Once the frozen 19-packet model comparison has all its receipts:

```sh
bash scripts/reproduce.sh batch-label
```

The [development protocol](phase1/infoorg/batching-dev-protocol.md)
predates this control and lists additional unrun plans. The released
results cover only the bounded four-arm filename-label follow-up on the
two development packets. Labels affect successful batch observations;
a run with no labeled response cannot measure the effect of labels.

## Render the figures

```sh
python -m pip install -r requirements-figures.txt
python figures/render_study_figures.py --out-dir figures
```

Pass `--results-dir phase1/infoorg` to plot a complete local replay
instead of the committed summaries. Keep new raw output and rendered
figures out of the repository.

## Follow-up diagnostics

The [follow-up export](results/follow-up/README.md) contains the observed
action and file-state metrics. To sample again, first reproduce the primary
runs; the recovery script extracts six prefixes from the generated native
transcripts. Its first verify step freezes their hashes, which bind the local
model-visible paths. An exact historical replay cannot be inferred from a
different directory. Only the code, protocols and derived results are public.

From `phase1/infoorg`, run the controlled studies in order:

```sh
bash ../setup/restore-coder3.sh
bash restore-execution-inputs.sh
python execution_study.py --verify
python recovery_study.py --verify
flock -n /tmp/freehand-inference.lock bash -c 'ulimit -v 7714843; python -u recovery_study.py'
bash run-execution-after-recovery.sh
bash run-recovery-live.sh 9>/tmp/freehand-inference.lock
python audit_recovery_intent.py
python audit_recovery_live.py
```

For the no-sampling template and parser check, see
[template-probe](phase1/infoorg/template-probe/README.md).
