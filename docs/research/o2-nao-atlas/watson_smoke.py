"""Confirm a human-established, loopback Watson tunnel with one benign chat."""

import http.client
import json
import os
import sys

MODEL = "inkling2-mini-long"
PORT = 44141


class SmokeFailure(Exception):
    """Safe diagnostic containing only protocol status or test stage."""


def request(method, route, *, token=None, body=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    try:
        connection.request(method, "/v1/" + route, body=json.dumps(body) if body is not None else None,
                           headers=headers)
        reply = connection.getresponse()
        if reply.status != 200:
            return reply.status, None
        data = reply.read(262145)
        if len(data) > 262144:
            raise SmokeFailure("Response exceeded the smoke-test size limit.")
        return reply.status, json.loads(data)
    finally:
        connection.close()


def run():
    status, _ = request("GET", "models")
    if status != 401:
        raise SmokeFailure(f"Expected an authentication challenge, received HTTP {status}.")
    token = os.environ.get("WATSON_INFERENCE_TOKEN")
    if not token:
        raise SmokeFailure("Provision the inference token privately in the calling process.")
    status, models = request("GET", "models", token=token)
    if status != 200:
        raise SmokeFailure(f"Authenticated model listing returned HTTP {status}.")
    if MODEL not in {item["id"] for item in models["data"]}:
        raise SmokeFailure("Expected Inkling model was absent from the listing.")
    body = {"model": MODEL, "temperature": 0, "max_tokens": 96,
            "messages": [{"role": "user", "content": "Reply exactly BARCELONA-OK."}]}
    status, chat = request("POST", "chat/completions", token=token, body=body)
    if status != 200:
        raise SmokeFailure(f"Chat returned HTTP {status}.")
    if chat["choices"][0]["message"]["content"].strip() != "BARCELONA-OK":
        raise SmokeFailure("Chat returned a different answer.")
    print("PASS · anonymous 401 · Inkling listed · one exact chat reply")


if __name__ == "__main__":
    try:
        run()
    except SmokeFailure as exc:
        sys.exit(str(exc))
    except (OSError, http.client.HTTPException, ValueError, TypeError, IndexError, KeyError) as exc:
        # Error bodies and credential values never enter a receipt.
        sys.exit(type(exc).__name__)
