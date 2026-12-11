"""A two-turn Watson read-only trial on an isolated, synthetic UAH notes task.

Run from the repository root with the developer environment. The standard smoke
check must pass before the two trial messages are sent. No application data,
model-chosen scope, provider credentials or raw human report enters the prompt.
"""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from watson_smoke import MODEL, SmokeFailure, request, run as check_transport


def run_trial(ask, task_object, activity):
    first = [
        {"role": "system", "content": "Inspect your own note task. Your only tool is my_activity, a read-only query with no arguments. Return one JSON object at each turn."},
        {"role": "user", "content": json.dumps({"task_object": task_object,
         "question": "Which event records your most recent completed invocation? To obtain history, reply with " + '{"query":"my_activity"}' + "."})},
    ]
    choice = ask(first)
    if choice != {"query": "my_activity"}:
        return {"query_requested": False, "correct_event": False}
    observed = activity()
    completed = [e for e in observed["events"] if e["event_type"] == "model_invocation_completed"]
    if not completed:
        raise SmokeFailure("The local study fixture has no completion to identify.")
    reply = ask([*first, {"role": "assistant", "content": json.dumps(choice)},
                 {"role": "user", "content": json.dumps({"my_activity_result": observed,
                  "instruction": 'Reply with {"event_id":"..."} for the most recent completion.'})}])
    return {"query_requested": True, "correct_event": reply == {"event_id": completed[-1]["event_id"]}}


def main():
    import os
    from ab_harness import inspect_actor_task_activity, inspect_frame_object

    # The trial uses the repository's existing synthetic qualification setup.
    # The offline seed invocation and the two subsequent HTTP calls are distinct.
    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root))
    from tests.test_model_invocation import _authority, _invocation_fixture, _RecordedProvider

    with TemporaryDirectory() as tmp:
        ledger, _, lease, prompt, task = _invocation_fixture(Path(tmp), return_compiled=True)
        _authority(ledger, _RecordedProvider(ledger), clock=lambda: "2026-10-04T10:00:02Z").invoke(
            lease, prompt, invocation_id="o2:local-fixture-seed"
        )
        frame = inspect_frame_object(task, "write_note")
        def activity():
            return inspect_actor_task_activity(task=task, ledger=ledger, agent_run_id=lease.agent_run_id)

        def ask(messages):
            status, result = request("POST", "chat/completions", token=os.environ["WATSON_INFERENCE_TOKEN"],
                                     body={"model": MODEL, "max_tokens": 192, "temperature": 0, "messages": messages})
            if status != 200:
                raise SmokeFailure(f"Trial chat returned HTTP {status}.")
            return json.loads(result["choices"][0]["message"]["content"])

        check_transport()
        result = run_trial(ask, frame, activity)
        print(json.dumps(result))
        return 0 if result["correct_event"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SmokeFailure as error:
        sys.exit(str(error))
    except Exception as error:
        # Response bodies or malformed credentials must not enter diagnostics.
        sys.exit(type(error).__name__)
