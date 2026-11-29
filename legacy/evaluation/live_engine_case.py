"""Run controlled artwork failures through Express and the real Python NST engine."""
import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time

import httpx

from dotenv import load_dotenv
from run_artwork_case import prepare_backend, wait_until_ready

PROJECT = Path(__file__).resolve().parents[1]


sys.path.insert(0, str(PROJECT))


def launch(stack, command, cwd, env):
    process = subprocess.Popen(command, cwd=cwd, env=env)
    def stop():
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    stack.callback(stop)
    return process


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine-python", default="/opt/anaconda3/bin/python3")
    parser.add_argument("--engine-dir", type=Path, default=Path.home() / "Desktop/NST-MERN/ai-service")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    load_dotenv()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    backend = "http://127.0.0.1:5082"
    engine = "http://127.0.0.1:5083"
    with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
        target = Path(directory)
        prepare_backend(PROJECT, target)
        cutoff = target / "deadline"
        cutoff.write_text("60000")
        hidden = target / "hide-records"
        pause = target / "engine-paused"
        env = dict(os.environ, NST_PAUSE_FILE=str(pause), NST_ENGINE_DIR=str(args.engine_dir), NST_DEADLINE_FILE=str(cutoff),
                   NST_HIDE_RECORDS_FILE=str(hidden), AI_SERVICE_URL=engine, ARTWORK_EVAL_PORT="5082",
                   JWT_SECRET=secrets.token_hex(32))
        env.pop("GROQ_API_KEY", None)
        env.pop("MONGODB_URI", None)
        process = launch(stack, [args.engine_python, "-m", "uvicorn", "live_engine:app",
                                 "--port", "5083", "--host", "127.0.0.1"], PROJECT / "engine", env)
        client = stack.enter_context(httpx.Client(trust_env=False, timeout=65))
        for _ in range(600):
            if process.poll() is not None:
                raise RuntimeError("Engine exited before startup")
            try:
                if client.get(engine + "/api/health").is_success:
                    break
            except httpx.ConnectError:
                pass
            time.sleep(.1)
        else:
            raise RuntimeError("Engine startup timed out")
        # Generate a valid input using the engine environment's image library.
        image = subprocess.check_output([args.engine_python, "-c",
            "from PIL import Image; import sys; Image.new('RGB',(64,64),'orange').save(sys.stdout.buffer,'PNG')"])
        files = {name: (name + ".png", image, "image/png") for name in ("content", "style")}
        baseline = client.post(engine + "/api/stylize", files=files)
        baseline.raise_for_status()
        if not baseline.content.startswith(b"\xff\xd8"):
            raise RuntimeError("Expected a baseline JPEG")
        cutoff.write_text("1")
        node = launch(stack, ["node", "server.js"], target, env)
        wait_until_ready(client, backend, node)
        token = subprocess.check_output(["node", "-e", "process.stdout.write(require('jsonwebtoken').sign("
            "{id:'000000000000000000000001',name:'Evaluation'},process.env.JWT_SECRET,{expiresIn:600}))"],
            cwd=target, env=env, text=True)
        for case in ("visible", "unavailable"):
            if case == "unavailable":
                cutoff.write_text("1")
                hidden.touch()
            response = client.post(backend + "/api/generate", files=files, cookies={"token": token})
            rid = response.headers["x-request-id"]
            logs = client.get(backend + "/diagnostics/logs").json()["entries"]
            if response.status_code != 500 or not any(rid + " upstream HTTP " + "504" in x["message"] for x in logs):
                raise RuntimeError("The request did not produce the intended upstream timeout")
            alert = {"service": "nst-backend", "endpoint": "POST /api/generate",
                     "http_status": response.status_code, "request_id": rid}
            path = output / (case + "-alert.json")
            path.write_text(json.dumps(alert))
            trace_path = output / (case + ".json")
            subprocess.run([sys.executable, str(PROJECT / "agent.py"), str(path), "--version", "v4",
                            "--output", str(trace_path)], check=True,
                           env=dict(os.environ, RESOLVEAI_ENGINE_URL=engine, RESOLVEAI_BASE_URL=backend))
if __name__ == "__main__":
    main()
