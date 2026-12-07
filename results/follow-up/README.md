# Recovery and execution checks

This folder contains derived metrics only. It does not include model replies,
public benchmark text, raw transcripts or weights. None of the follow-up
episodes changes the primary 19-task results.

- **Denial replay:** Qwen3-4B returned 5/6 valid native retries with specific
  feedback, versus 0/6 under the original message and 0/5 returned under
  generic feedback (one timeout). Qwen2.5-Coder-3B returned no native calls;
  4/6 specific replies had a compliant command in leading plain-text JSON.
- **Template check:** On one preserved input, the two pinned server
  configurations rendered the same prompt. Both linked parser tests emitted
  one native call for the wrapped command and no tool call for its bare JSON.
  No command was executed or model sampled in the parser check.
- **Simulated filing:** Typed calls reached exact state in 2/4 BFCL-derived
  development cases; literal commands reached it in 0/4. This is not an
  official BFCL score. An unscored preflight hit a server allocation limit;
  all reported runs used the same 4,096 context.
- **Live Freehand:** Two matched packets, with both arms exposed and matched
  pre-denial transcript content (volatile call IDs excluded). Specific feedback
  restored both listing retries, but neither it nor generic feedback placed
  any of the 85 files or scored above zero.

The live runs are a scoped mechanism test on previously seen packets, not an
independent estimate of generalization. The 36 replay requests propose actions
without executing them.
