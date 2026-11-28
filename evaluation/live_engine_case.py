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
from urllib.parse import urlsplit

from dotenv import load_dotenv
from groq import Groq
from run_artwork_case import prepare_backend, wait_until_ready

PROJECT = Path(__file__).resolve().parents[1]


sys.path.insert(0, str(PROJECT))
from recovery_planner import plan_and_recover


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
    parser.add_argument("--recover", action="store_true", help="Offer V5 deadline recovery with approval")
    parser.add_argument("--recovery-checks", action="store_true",
                        help="Run the decline and failed-retry scenarios instead")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.recovery_checks and not args.recover:
        parser.error("--recovery-checks requires --recover")
    cases = ("decline", "failed-retry") if args.recovery_checks else ("visible", "unavailable")
    if args.recover and not args.recovery_checks:
        cases = ("visible", "transient", "paused", "unavailable")
    load_dotenv()
    planner = Groq(timeout=30, max_retries=0) if args.recover else None
    unexpected = []
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    backend = "http://127.0.0.1:5082"
    engine = "http://127.0.0.1:5083"
    with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
        target = Path(directory)
        prepare_backend(PROJECT, target, recovery=args.recover)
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
        def verify_artwork():
            response = client.post(backend + "/api/generate", files=files, cookies={"token": token})
            result = {"http_status": response.status_code, "valid_jpeg": False}
            if response.status_code != 201 or response.json().get("success") is not True:
                return result
            image_path = urlsplit(response.json()["artwork"]["resultImage"]).path
            if not image_path.startswith("/uploads/"):
                return result
            download = client.get(backend + image_path)
            result["image_http_status"] = download.status_code
            if download.status_code == 200:
                check = subprocess.run([args.engine_python, "-c",
                    "from PIL import Image; import io,sys; "
                    "im = Image.open(io.BytesIO(sys.stdin.buffer.read())); "
                    "im.load(); sys.exit(im.format != 'JPEG')"],
                    input=download.content, capture_output=True)
                result["valid_jpeg"] = check.returncode == 0
            return result

        for case in cases:
            if case == "failed-retry":
                # Make the engine observe the healthy deadline again before inducing the timeout.
                cutoff.write_text("60000")
                client.post(engine + "/api/stylize", files=files).raise_for_status()
                cutoff.write_text("1")
            if case in ("transient", "paused"):
                cutoff.write_text("60000")
                pause.touch()
            if case == "unavailable":
                cutoff.write_text("1")
                hidden.touch()
            response = client.post(backend + "/api/generate", files=files, cookies={"token": token})
            rid = response.headers["x-request-id"]
            logs = client.get(backend + "/diagnostics/logs").json()["entries"]
            expected = "503" if case in ("transient", "paused") else "504"
            if case != "paused":
                pause.unlink(missing_ok=True)
            if response.status_code != 500 or not any(rid + " upstream HTTP " + expected in x["message"] for x in logs):
                raise RuntimeError("The request did not produce the intended upstream timeout")
            alert = {"service": "nst-backend", "endpoint": "POST /api/generate",
                     "http_status": response.status_code, "request_id": rid}
            path = output / (case + "-alert.json")
            path.write_text(json.dumps(alert))
            trace_path = output / (case + ".json")
            subprocess.run([sys.executable, str(PROJECT / "agent.py"), str(path), "--version", "v4",
                            "--output", str(trace_path)], check=True,
                           env=dict(os.environ, RESOLVEAI_ENGINE_URL=engine, RESOLVEAI_BASE_URL=backend))
            if args.recover:
                retry_attempted = False

                def retry():
                    nonlocal retry_attempted
                    retry_attempted = True
                    if case == "failed-retry":
                        (target / "fail-recovery-storage").touch()
                    return verify_artwork()

                if case == "decline":
                    print("Decline test. Type no at the approval prompt.", flush=True)
                elif case == "failed-retry":
                    print("Rollback test. Type yes at the approval prompt.", flush=True)
                def live_state(request_id):
                    record = client.get(engine + "/diagnostics/engine/metrics", params={"request_id": request_id})
                    return (record.json() if record.is_success else {},
                            client.get(engine + "/api/health").is_success)

                trace = json.loads(trace_path.read_text())
                result = plan_and_recover(planner, trace["model"], trace, cutoff, retry, live_state, pause_file=pause)
                result["deadline_after_ms"] = int(cutoff.read_text())
                result["retry_attempted"] = retry_attempted
                if case == "decline":
                    passed = (result["status"] == "declined" and not retry_attempted
                              and result["deadline_after_ms"] == 1)
                    result["check_passed"] = passed
                elif case == "failed-retry":
                    passed = (result["status"] == "verification_failed" and retry_attempted
                              and result.get("verification", {}).get("http_status") == 500
                              and result.get("rolled_back") is True
                              and result["deadline_after_ms"] == 1)
                    result["check_passed"] = passed
                if case in ("visible", "transient"):
                    expected_tool = "retry_artwork_request" if case == "transient" else "restore_engine_deadline"
                    result["check_passed"] = result.get("selected_tool") == expected_tool and result["status"] == "recovered"
                if case == "paused":
                    result["check_passed"] = (result.get("selected_tool") == "resume_engine"
                                              and result["status"] == "recovered" and not pause.exists())
                    pause.unlink(missing_ok=True)
                if case == "unavailable":
                    result["check_passed"] = result["status"] == "no_action" and not retry_attempted
                if result.get("check_passed") is False:
                    unexpected.append(case)
                (output / f"{case}-recovery.json").write_text(json.dumps(result, indent=2) + "\n")
                print(f"V5 {case}: {result['status']}", flush=True)
    if unexpected:
        parser.exit(1, "Recovery checks did not pass: " + ", ".join(unexpected) + "\n")

if __name__ == "__main__":
    main()
