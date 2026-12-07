"""CPU server for short file-operation controls on a 4,096 context."""
import hashlib
import json
import os
import socket
import subprocess
import time
from contextlib import contextmanager
from urllib.request import urlopen
from recovery_study import P

@contextmanager
def server(model):
    setup = P.parent / "setup"
    _, _, name, sha, n_bytes = (setup / f"{model}-pin.tsv").read_text().strip().split("\t")
    weights = setup / name
    with weights.open("rb") as f:
        assert weights.stat().st_size == int(n_bytes) and hashlib.file_digest(f, "sha256").hexdigest() == sha
    binary = setup / "llama-b13034/llama-server"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with (P / "execution-study" / f"{model}-server.log").open("a") as log:
        proc = subprocess.Popen([str(binary), "-m", str(weights), "-t", "4", "-tb", "4",
                                 "-ngl", "0", "-np", "1", "-c", "4096", "--host", "127.0.0.1",
                                 "--port", str(port), "--no-webui", "--no-webui-mcp-proxy",
                                 "--jinja", "--reasoning", "off", "--no-context-shift"],
                                stdout=log, stderr=log,
                                env={**os.environ, "LD_LIBRARY_PATH": str(binary.parent)})
        try:
            for _ in range(200):
                if proc.poll() is not None:
                    raise RuntimeError("inference server exited")
                try:
                    with urlopen(base + "/health", timeout=3) as h:
                        if json.load(h).get("status") == "ok":
                            break
                except OSError:
                    pass
                time.sleep(.5)
            else:
                raise RuntimeError("server not ready")
            yield base
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

