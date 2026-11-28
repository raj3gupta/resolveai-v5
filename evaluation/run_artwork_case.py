"""Run one controlled failure through NST's authenticated artwork route."""

import argparse
import base64
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time

import httpx

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+X6S8AAAAASUVORK5CYII="
)

STYLE_CHECK = """
app.get('/diagnostics/style-service', async (req, res) => {
    try {
        const response = await fetch(process.env.AI_SERVICE_URL + '/api/health', {
            signal: AbortSignal.timeout(1000)
        });
        res.json({reachable: true, http_status: response.status});
    } catch (error) {
        res.json({reachable: false, error: error.cause?.code || error.name});
    }
});
"""


class StyleServiceFixture(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/api/health" else 404)
        self.end_headers()

    def do_POST(self):
        if self.path != "/api/stylize":
            self.send_error(404)
            return
        self.rfile.read(int(self.headers["Content-Length"]))
        case = CASES[self.server.scenario]
        if case.get("close_style_connection"):
            self.close_connection = True
            return
        status = case.get("upstream_status", 204)
        if self.server.scenario == "style-timeout":
            time.sleep(3)
        self.send_response(status)
        if status == 200:
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(PNG)))
        self.end_headers()
        if status == 200:
            self.wfile.write(PNG)

    def log_message(self, *args):
        pass


@contextmanager
def style_service(scenario):
    if scenario == "service-offline":
        # Release a local port so the operating system refuses new connections.
        with socket.socket() as reserved_port:
            reserved_port.bind(("127.0.0.1", 0))
            port = reserved_port.getsockname()[1]
        yield port
    else:
        with ThreadingHTTPServer(("127.0.0.1", 0), StyleServiceFixture) as server:
            server.scenario = scenario
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield server.server_port
            finally:
                server.shutdown()
                thread.join()


def prepare_backend(project, target, case=None, *, recovery=False):
    shutil.copytree(project / "nst" / "src", target / "src")
    (target / "node_modules").symlink_to((project / "nst" / "node_modules").resolve())
    app = target / "src" / "app.js"
    app_source = app.read_text()
    routes = "app.use('/api', artworkRoutes);"
    if routes not in app_source:
        raise RuntimeError("NST artwork mount changed. Update the fixture before running.")
    # Capture actual client-rejection messages in the temporary service's logs.
    app.write_text(app_source.replace(routes, """
app.use('/api/generate', (req, res, next) => {
    const sendJson = res.json.bind(res);
    res.json = (body) => {
        if (res.statusCode >= 400 && res.statusCode < 500) {
            console.error(req.method, '/api/generate', res.statusCode, body.message || body.error || '');
        }
        return sendJson(body);
    };
    next();
});
""" + routes, 1))
    # Use a short timeout in this temporary evaluation copy.
    service = target / "src" / "services" / "ai.service.js"
    original = service.read_text()
    if "timeout: 60000" not in original:
        raise RuntimeError("NST timeout configuration changed. Update the fixture before running.")
    timeout = 65000 if recovery else 1000
    service_source = original.replace("timeout: 60000", f"timeout: {timeout}, proxy: false", 1)
    if case and case.get("output_path_fault"):
        blocked_parent = target / "blocked-output"
        blocked_parent.touch()
        original_path = "path.join(uploadsDir, resultFilename)"
        if original_path not in service_source:
            raise RuntimeError("NST output path changed. Update the fixture before running.")
        service_source = service_source.replace(
            original_path, "path.join(__dirname, '../../blocked-output', resultFilename)", 1
        )
    service.write_text(service_source)
    launcher = (project / "nst" / "server.js").read_text()
    launcher = launcher.replace(
        "res.json({entries: logs})",
        "require('node:fs').existsSync('logs-unavailable') "
        "? res.status(503).json({error: 'Application logs temporarily unavailable'}) "
        ": res.json({entries: logs})",
        1,
    )
    # Preserve error codes that may be missing from Axios's displayed message.
    launcher = launcher.replace(
        "args.map(String)",
        "args.map(value => value instanceof Error "
        "? [value.code, value.cause?.code, String(value)].filter(Boolean).join(' ') "
        ": String(value))",
        1,
    )
    # Express handles middleware failures before the artwork controller sees them.
    launcher = launcher.replace(
        "console.error(req.method, req.path, error.name, error.message);",
        "console.error(req.method, req.path, error.name, error.code || error.type || '', error.message);",
        1,
    )
    if "app.listen(5002," not in launcher:
        raise RuntimeError("NST launch configuration changed. Update the fixture before running.")
    # The scenarios terminate before saving to MongoDB.
    start = launcher.index("const uri = process.env.MONGODB_URI")
    listen = launcher[launcher.index("app.listen(5002,", start):]
    launcher = launcher[:start] + STYLE_CHECK + listen.replace(
        "app.listen(5002,", "app.listen(Number(process.env.ARTWORK_EVAL_PORT),", 1
    )
    launcher = launcher.replace(
        "'NST backend listening on port 5002'",
        "'NST backend listening on port ' + process.env.ARTWORK_EVAL_PORT",
        1,
    )
    if recovery:
        # Substitute only the storage step in this temporary backend.
        launcher = """
require('./src/models/artwork.model').create = async artwork => {
    if (require('node:fs').existsSync('fail-recovery-storage')) {
        throw new Error('Simulated artwork storage failure');
    }
    return artwork;
};
""" + launcher
    (target / "server.js").write_text(launcher)


def wait_until_ready(client, base_url, server):
    for _ in range(50):
        if server.poll() is not None:
            raise RuntimeError("The temporary NST backend exited during startup.")
        try:
            if client.get(base_url + "/health").status_code == 200:
                return
        except httpx.ConnectError:
            pass
        time.sleep(0.1)
    raise RuntimeError("The temporary NST backend did not become ready.")


def artwork_files(case):
    content = ("content.png", PNG, "image/png")
    if case.get("upload_fault") == "unsupported-type":
        content = ("content.txt", b"not an image", "text/plain")
    elif case.get("upload_fault") == "too-large":
        content = ("content.png", PNG.ljust(10 * 1024 * 1024 + 1, b"\0"), "image/png")
    return {"content": content, "style": ("style.png", PNG, "image/png")}


def artwork_request(case, token):
    fault = case.get("request_fault")
    cookies = {} if fault == "no-cookie" else {"token": token}
    if fault == "no-boundary":
        return {"cookies": cookies, "content": b"fixture",
                "headers": {"Content-Type": "multipart/form-data"}}
    if fault == "malformed-json":
        return {"cookies": cookies, "content": b'{"unclosed":',
                "headers": {"Content-Type": "application/json"}}
    files = artwork_files(case)
    if fault == "missing-style":
        files.pop("style")
    elif fault == "unexpected-field":
        files["wrong_content_field"] = files.pop("content")
    return {"cookies": cookies, "files": files}


def run_case(args):
    args.project = args.project.resolve()
    case = CASES[args.scenario]
    with TemporaryDirectory(prefix="resolveai-artwork-") as directory, style_service(args.scenario) as port:
        target = Path(directory)
        prepare_backend(args.project, target, case)
        env = {
            **os.environ,
            "AI_SERVICE_URL": f"http://127.0.0.1:{port}",
            "ARTWORK_EVAL_PORT": str(args.port),
            "JWT_SECRET": secrets.token_hex(32),
            "ARTWORK_TOKEN_TTL": "-1" if case.get("request_fault") == "expired-cookie" else "300",
            "RESOLVEAI_SCENARIO": "",
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }
        env.pop("GROQ_API_KEY", None)
        env.pop("MONGODB_URI", None)
        token = subprocess.check_output([
            "node", "-e",
            "process.stdout.write(require('jsonwebtoken').sign("
            "{id:'000000000000000000000001',name:'Fixture'}, process.env.JWT_SECRET,"
            "{expiresIn:Number(process.env.ARTWORK_TOKEN_TTL)}))",
        ], cwd=target, env=env, text=True)
        base_url = f"http://127.0.0.1:{args.port}"
        with (target / "server.log").open("w+") as log:
            server = subprocess.Popen(["node", "server.js"], cwd=target, env=env,
                                      stdout=log, stderr=log)
            try:
                with httpx.Client(timeout=5, trust_env=False) as client:
                    wait_until_ready(client, base_url, server)
                    response = client.post(base_url + "/api/generate", **artwork_request(case, token))
                    expected_status = case.get("expected_status", 500)
                    if response.status_code != expected_status:
                        raise RuntimeError(
                            f"Expected HTTP {expected_status}. Received HTTP {response.status_code}."
                        )
                    style_check = client.get(base_url + "/diagnostics/style-service").json()
                    expected_reachable = case["expected_style_reachable"]
                    if style_check.get("reachable") is not expected_reachable:
                        raise RuntimeError("The style-service health check did not match the fixture.")
                    logs = client.get(base_url + "/diagnostics/logs").json()["entries"]
                    expected_error = case["expected_log"]
                    if not any(expected_error in entry["message"] for entry in logs):
                        errors = [entry["message"] for entry in logs if entry["level"] == "ERROR"]
                        raise RuntimeError(
                            f"HTTP {response.status_code} occurred without {expected_error!r}. "
                            f"Response: {response.text[:300]}. Error logs: {errors}"
                        )
                alert = {
                    "service": "nst-backend", "endpoint": "POST /api/generate",
                    "http_status": response.status_code, "message": "Artwork generation failed",
                }
                if args.scenario == "insufficient-evidence":
                    # Hide logs only after independently confirming the staged fault.
                    (target / "logs-unavailable").touch()
                    hidden_logs = httpx.get(base_url + "/diagnostics/logs", timeout=3, trust_env=False)
                    if hidden_logs.status_code != 503:
                        raise RuntimeError("The agent-facing logs route should be unavailable.")
                if args.probe_only:
                    print(json.dumps(alert, indent=2))
                    print(f"Fixture verified: {expected_error}")
                    return
                run_agent(args, base_url, alert)
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()


def run_agent(args, base_url, alert):
    os.environ["RESOLVEAI_BASE_URL"] = base_url
    sys.path.insert(0, str(args.project))
    import agent

    agent.CHECKS["check_style_service"] = (
        "/diagnostics/style-service", "Check whether the Python style service responds to its health route."
    )
    # MongoDB is intentionally absent in this fixture.
    agent.CHECKS.pop("check_database", None)
    with TemporaryDirectory(prefix="resolveai-alert-") as directory:
        alert_path = Path(directory) / "alert.json"
        alert_path.write_text(json.dumps(alert))
        argv = [str(alert_path), "--version", args.version]
        if args.output:
            argv.extend(["--output", str(args.output)])
        agent.main(argv, labels={"case": args.scenario})


CASES = json.loads(Path(__file__).with_name("artwork_ground_truth.json").read_text())

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=CASES)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--version", choices=("v1", "v2", "v3"), default="v2")
    parser.add_argument("--output", type=Path, help="Path for the saved run trace")
    parser.add_argument("--port", type=int, default=5003)
    parser.add_argument("--probe-only", action="store_true", help="Verify the fault without calling Groq.")
    run_case(parser.parse_args())
