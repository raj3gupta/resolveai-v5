"""One approval-gated recovery action for the temporary engine evaluator."""
from pathlib import Path

import httpx


def propose_restore(trace):
    diagnosis = trace.get("diagnosis") or {}
    if diagnosis.get("category") != "application_error":
        return None

    request_id = trace["alert"]["request_id"]
    engine_records = {
        call["name"]: call["result"]["body"]
        for call in trace["tool_calls"]
        if call["name"] in ("get_engine_metrics", "get_engine_config_history")
        and call["result"].get("http_status") == 200
        and isinstance(call["result"].get("body"), dict)
        and call["result"]["body"].get("request_id") == request_id
    }
    metrics = engine_records.get("get_engine_metrics", {})
    config = engine_records.get("get_engine_config_history", {})
    active = config.get("active_deadline_ms")
    previous = config.get("previous_deadline_ms")
    processing = metrics.get("measured_processing_ms")
    if (metrics.get("outcome") == "deadline exceeded"
            and metrics.get("processing_started") is True
            and type(active) is int and type(previous) is int
            and type(processing) in (int, float)
            and 0 < active < processing < previous <= 60000):
        return {"request_id": request_id, "active_deadline_ms": active,
                "restore_deadline_ms": previous, "measured_processing_ms": processing}
    return None


def recover(trace, deadline_file: Path, verify_artwork, *, approve=input):
    plan = propose_restore(trace)
    if plan is None:
        return {"status": "no_action", "reason": "The request records do not justify restoring a deadline."}
    active = plan["active_deadline_ms"]
    previous = plan["restore_deadline_ms"]
    request_id = plan["request_id"]
    prompt = (f"Request {request_id} exceeded the {active} ms engine deadline. "
              f"Restore the previous {previous} ms setting in the temporary engine "
              "and submit a new artwork request? Type yes to approve: ")
    try:
        approved = approve(prompt).strip().lower() == "yes"
    except (EOFError, KeyboardInterrupt):
        approved = False
    if not approved:
        return {"status": "declined", "plan": plan}
    if int(deadline_file.read_text()) != active:
        return {"status": "stale_plan", "plan": plan}

    deadline_file.write_text(str(previous))
    result = {"status": "verification_failed", "plan": plan}
    try:
        result["verification"] = verify_artwork()
        if result["verification"].get("valid_jpeg"):
            result["status"] = "recovered"
    except (httpx.HTTPError, OSError, ValueError) as error:
        result["verification_error"] = type(error).__name__
    finally:
        if result["status"] != "recovered":
            deadline_file.write_text(str(active))
            result["rolled_back"] = True
    return result
