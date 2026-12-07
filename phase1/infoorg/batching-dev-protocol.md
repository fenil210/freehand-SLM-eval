# Mechanism probe: batching versus a first-write policy (not run)
Development-only factorial, forbidden on the current 19 evaluation packets.
Hold Freehand release, Qwen checkpoint, allowed operation semantics,
32-turn ceiling, 470 s wall ceiling, files and official scoring fixed.
Two independently toggled additions to the matched native prompt:
B asks the model to batch existing reads; W asks for the first supported
move before it exhausts the inbox. Identification is limited to these
instruction changes on this model; no claim about a universal policy.
The control matches native instructions without either addition. Each arm
uses an opaque equally long work directory ID. Work starting from
Design/mini-001 and Recap/mini-001 is exploratory because both were
previously examined. Before calling the comparison a win, compare
official Structure Score, actual coverage and elapsed time jointly to
control, one-shot direct decoding, and silhouette. Keep time to first move
and reads per turn as manipulation checks, not measures of final quality.
A nonzero score after moving some files does not suffice because shared
inbox geometry can contribute agreement. Run the same inbox diagnostic.
No model calls requested from this script until explicitly launched as
a separate development stage; leave all held-out queue contents unchanged.

## Listing syntax control (also unrun)
A distinct post-hoc development arm can swap the guard for LexicalGuard and
keep the matched original instruction text. Only literal equivalent inbox
listings are accepted after validation; path boundaries, file reads and
moves are unchanged. The three added forms are exact inbox trailing slash,
inbox text-file wildcard after a no-symlink inventory check, and an exact
list of known existing file IDs. Pipes, substitutions, arbitrary flags,
or paths outside the fixture remain prohibited. Compare to the original
control with identical evidence and generation limits. Treat this as a
test of the syntax restriction, not a test of unrestricted Freehand.

## File attribution control (also unrun)
On all held-out inputs none of 839 records ended with a newline or
contained its own filename ID. The original permitted batch cat is
literal concatenation without file delimiters: asking for single reads
can be useful for associating text with IDs. Keep original commands,
guard and model budget, and add distinct filename markers in the
observation for a successfully executed validated batch read, with a
fixed 30 kB data limit. Compare labels versus control on the original
prompt and batch_labels versus batch on exactly the same batch
instruction. No additional shell capability. The diagnostic does not
change any completed evaluation or prove why Qwen chose single reads.

## Native shell parity (scripted check passed; model arm unrun)
An additional development option uses the normal Freehand dispatcher with
exact literal bounded GNU tail syntax, not the Python tool-return formatter.
A scripted two-file check verifies the native headers map to the right
bytes, while path escapes, pipes, duplicates, globs, symlinks, and
oversize batches remain prohibited. Because the agent must be told the
new exact command form, this comparison changes command affordance and
task instructions; it is a triangulation check, not a one-factor estimate.
If labeled batches outperform unlabelled ones, a follow-up direct binding
test should compare raw, boundary-only, and exact-ID-header presentations
of the same public bytes with balanced position and frozen exact targets.
No such model inference ran or was inserted into the held-out queue.

## Folder creation syntax (unrun)
One held-out baseline attempted several valid two-level directories in a
single mkdir invocation, which the original per-command guard rejected; it
then stated folder creation and movement were not available and stopped.
The development-only folder_batch condition keeps prompts, listing, and
move rules unchanged but admits two to eight distinct original-valid
folder paths in a literal mkdir invocation. This is a separate check of
command syntax and not part of the frozen held-out estimate. A move was
not attempted on the observed task; the causal effect of accepting the
directory command is unknown.

## Same-policy folder rejection feedback (unrun)
For valid-looking batched mkdir calls that are still rejected, a separate
pair keeps the original tool policy, commands, task prompt, and all resource
caps fixed. It varies only an original-policy reminder versus specific
one-directory retry guidance, matched in response character length
(not established token length). Compare both to the unmodified control.
Measure a valid next retry, inaccurate capability claims, placements, and
final grouping. A run where no qualifying denial occurs is an unexposed
condition, not evidence against the mechanism. Do not compare a feedback
effect to the folder_batch condition as if both had the same affordance.

## Bounded first follow-up
After the 19-task frozen stage is complete, run only the matched batch
versus batch_labels contrast on the two predetermined development tasks,
using the fixed alternating sequence in run-batch-label-followup.sh.
This is the shortest check of the specific filename attribution
hypothesis, not evaluation on unseen tasks. A lack of actual multi-file
reads is lack of exposure, not evidence that headers do not work.
Record both runs per task, including intact-but-unplaced outputs and all
budget failures. Whether another ablation is worth running depends
on evidence, not on a desire to end with a positive claim.
