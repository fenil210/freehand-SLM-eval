# Same-prefix rejection recovery, diagnostic (fixed before new inference)

Select the first natural rejected glob-list request from each of the first
two frozen Design packets and first two frozen Recap packets with one, and
all natural literal multi-directory requests seen in the frozen native arm
(two). Selection uses only the original command and denial, not scores
or future responses. Replay only the first occurrence per type/episode.
These previously observed source episodes are mechanism cases, not independent
holdout tests or a prevalence estimate.

For each exact preserved transcript through the denial, compare original
broad guard response, generic retry guidance, and operation-specific
guidance. Preserve the following progress note if present, tool schema,
model-visible directory paths, and all other text. Generic and specific
substitute strings have equal character length within each case; not
necessarily equal tokens. For every pair, assert equality of model requests
with only that tool result masked. Rotate three condition orders across
cases. Repeat on the frozen Qwen3-4B and pinned Qwen2.5-Coder-3B, one server
at a time with cache disabled, 4 CPU threads, 16k context, seed 0 and a 1,600
token bound. The second model receives Qwen3-generated histories; this is
a transfer check, not an on-policy run. Preserve full response and usage.

Primary endpoint: first returned tool call is a literal guard-accepted
correction of the rejected operation (for listing, ls or ls inbox; for
mkdir, exactly one of the originally requested folders). No commands from
model replies are executed. Report first-call acceptance, no tool calls,
identical rejected command, and other/unparseable. Report integer counts
and within-case changes per model and rejection type; no p-values or
population generalizations. The result tests one-step recovery, not final
hierarchy quality and not the unrestricted Freehand shell. No case or
threshold will be selected after looking at these responses.
