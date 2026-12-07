# No-sampling template audit

This compares the live `/apply-template` output on a preserved replay
request with a linked test using the same b13034 library and GGUF
template. It checks one historical argument and denial rendering,
then feeds one synthetic, harmless listing call in bare and wrapped
form to the pinned output parser. No model tokens are sampled and no
tool is executed. Do not reinterpret historical tool-call counts.

Pinned source archive: `llama.cpp` tag b13034; GitHub tarball SHA-256
`f36717e03d3314fc3b9b9da5f7724f15d95ff7395b0d180672a2997f341735fc`.
Recreate locally from the same binary and source releases:

```sh
c++ -std=c++17 -O0 -I"$source/common" -I"$source/include" -I"$source/ggml/include" \
    template-probe/parser_probe.cpp -L"$binary" -Wl,-rpath,"$binary" \
    -lllama-common -lllama -o /tmp/freehand-parser-probe
flock -n /tmp/freehand-inference.lock bash -c 'ulimit -v 7714843; python verify_template_probe.py /tmp/freehand-parser-probe' > template-probe/results.json
```

The command records hashes and verification outcomes; the full rendered
historical prompt is deliberately not written to a report.
