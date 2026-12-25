"""Measure visible stream latency and server-reported token rates for Phase 1."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
from threading import Barrier
from time import perf_counter
from urllib.request import Request, urlopen

# Aim for about 148 tokens including the chat template. Log the actual count.
PROMPT = """You are reviewing a compact Zig scheduler for a server that runs on two GPUs.
Explain how saving a prompt snapshot at a fixed interval can make several short
requests finish in separate rounds. Show what happens when eight clients arrive
at the same time and each sends a prompt of roughly the same length. Explain
which part of the work can be shared and which part still runs for every client.
Give a small example with numbers and show how to pick a minimum snapshot size.
End with two tests that would catch a change in behavior when a cached prompt
cannot be restored from disk. Keep the answer clear for a new maintainer."""
CODE = "Write a complete Python LRU cache with TTL expiration and unit tests."


def auth_headers():
    key = os.environ.get("API_KEY", "")
    path = os.environ.get("API_KEY_FILE")
    if key in ("", "0", "1"):
        if key != "1" and not (path and Path(path).is_file()):
            return {}
        if not path:
            raise ValueError("API_KEY=1 requires API_KEY_FILE")
        key = Path(path).read_text().splitlines()[0].partition(":")[-1].strip()
    if not key:
        raise ValueError("empty API key")
    return {"Authorization": "Bearer " + key}


def checked(payload):
    event = json.loads(payload)
    if "error" in event or event.get("type") == "error":
        raise ValueError("server returned an error event")
    return event


def measure(stream, start):
    first = usage = None
    for raw in stream:
        if not raw.startswith(b"data:"):
            continue
        data = raw[5:].strip()
        if data == b"[DONE]":
            break
        event = checked(data)
        if event.get("usage"):
            usage = event["usage"]
        for choice in event.get("choices", []):
            if choice.get("finish_reason") == "error":
                raise ValueError("generation failed")
            delta = choice.get("delta") or {}
            if first is None and (delta.get("content") or delta.get("reasoning_content")):
                first = perf_counter()
    else:
        raise ValueError("incomplete SSE stream")
    end = perf_counter()
    if first is None or not usage or usage.get("completion_tokens", 0) <= 0:
        raise ValueError("missing generated text or token usage")
    decode = end - first
    return dict(ttft_s=first-start, wall_s=end-start, decode_s=decode,
                prompt_tokens=usage["prompt_tokens"], completion_tokens=usage["completion_tokens"],
                tokens_per_s=usage["completion_tokens"]/decode)


def main(base, directory, repeats):
    base = base.rstrip("/")
    headers = auth_headers()
    with urlopen(Request(base + "/v1/models", headers=headers), timeout=15) as response:
        model = checked(response.read())["data"][0]["id"]

    def request(prompt, limit, seed, barrier=None):
        body = dict(model=model, messages=[dict(role="user", content=prompt)],
                    temperature=0.0, seed=seed, max_tokens=limit,
                    stream=True, stream_options={"include_usage": True})
        req = Request(base + "/v1/chat/completions", data=json.dumps(body).encode(),
                      headers={**headers, "Content-Type": "application/json"})
        if barrier:
            barrier.wait(timeout=10)
        start = perf_counter()
        with urlopen(req, timeout=180) as stream:
            return measure(stream, start)

    request("Return the single word READY.", 8, 1)
    for rep in range(1, int(repeats)+1):
        gate = Barrier(8)
        with ThreadPoolExecutor(max_workers=8) as pool:
            start = perf_counter()
            futures = [pool.submit(request, f"[{rep}/{i}] {PROMPT}", 192, 100+i, gate)
                       for i in range(8)]
            results = [f.result() for f in futures]
            wall = perf_counter() - start
        times = sorted(r["ttft_s"] for r in results)
        tokens = sum(r["completion_tokens"] for r in results)
        summary = dict(model=model, repeat=rep, c8=results, c8_wall_s=wall,
                       c8_ttfts_sorted_s=times, c8_wave_spread_s=times[-1]-times[0],
                       c8_total_tokens=tokens, c8_wall_tokens_per_s=tokens/wall,
                       c1_code=request(f"[{rep}] {CODE}", 512, 42))
        data = json.dumps(summary, indent=2)
        (Path(directory) / f"probe-{rep}.json").write_text(data + "\n")
        print(data, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
