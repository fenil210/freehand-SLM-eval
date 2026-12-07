# Explicit filing decisions, a state-based execution control

Four BFCL filesystem cases (1, 3, 16, 25), selected from public task
descriptions and pinned answer traces, ask for a move, two copies, a
copy with rename, and a copy. We isolate the first requested file-write
state; shell text and typed calls operate on exactly the same simulated
file map and have the same list, copy and move semantics. Virtual paths,
task wording, initial data, budgets and goal checks are identical. Use
absolute virtual paths to remove current-directory tracking. Later
questions and file-content operations are not included. This is an
adaptation and development control, **not** a BFCL leaderboard run and
not an independent semantic-organization benchmark.

The user goal states the selected file and destination, but does not
provide a command. Both interfaces can copy directly to a new filename.
Use Qwen3-4B on CPU, same pinned server, temperature zero, and 5 model
requests per episode, at most 4 function calls per response. One filesystem
map per episode, no actual shell, no writes outside that map. Alternate
which arm runs first. Test exact final file mapping, preservation of
content/source on copy, accepted and rejected operations, usage and time.
A reference executor must pass all four. Report this as competence at
specified write actions, not that the full Freehand runner improves.

Implementation preflight: a server allocation error prevented the first
two-arm attempt at 16,384 context from completing. Its one observed result
is kept separately and excluded. The reported experiment restarts both
interfaces at 4,096 context, with the same 8 GB memory ceiling, model,
tools and task rules. No other settings changed.
