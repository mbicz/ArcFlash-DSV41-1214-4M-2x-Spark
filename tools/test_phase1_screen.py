"""Offline screening checks. No real launcher or Docker daemon is involved."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import phase1_probe as probe


class ProbeTests(unittest.TestCase):
    def test_visible_output_and_usage(self):
        for field in ("content", "reasoning_content"):
            events = [{"choices": [{"delta": {"role": "assistant", "content": ""}}]},
                      {"choices": [{"delta": {field: "text"}}]},
                      {"choices": [], "usage": {"prompt_tokens": 148, "completion_tokens": 20}}]

            def stream():
                for i, event in enumerate(events):
                    clock.return_value = i + 1
                    yield b"data: " + json.dumps(event).encode()
                clock.return_value = 4
                yield b"data: [DONE]"

            with patch.object(probe, "perf_counter") as clock:
                result = probe.measure(stream(), 0)
            self.assertEqual(result["ttft_s"], 2)
            self.assertEqual(result["tokens_per_s"], 10)
            self.assertEqual(result["prompt_tokens"], 148)

    def test_failure_is_not_a_measurement(self):
        for stream in ([b'data: {"error":{}}'], [b"data: [DONE]"], []):
            with self.assertRaises(ValueError):
                probe.measure(stream, 0)

    def test_auth(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "key"
            path.write_text("label: example\n")
            for env in (dict(API_KEY="example"), dict(API_KEY="1", API_KEY_FILE=str(path))):
                with patch.dict(os.environ, env, clear=True):
                    self.assertEqual(probe.auth_headers(), {"Authorization": "Bearer example"})


class ScreenTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "tools").mkdir()
        (self.root / "scripts").mkdir()
        shutil.copy2(Path(__file__).with_name("phase1_knob_screen.sh"), self.root / "tools")
        (self.root / "scripts/config.sh").write_text("API_KEY=0\nAPI_KEY_FILE=''\n")
        (self.root / "tools/phase1_probe.py").write_text("pass\n")
        for name, body in {
            "docker": '[[ "$1" == image && "$2" == inspect && "$3" == pinned ]]',
            "stop.sh": 'echo stop >>trace',
            "start.sh": '''[[ $SCREEN_EXISTING_IMAGE == 1 && $IMAGE == pinned ]] || exit 2
echo "$PROFILE $PREPARE ${GRAPH_BUCKET:-default} ${ROCE_BLOCKS:-default}" >>trace
[[ "${ROCE_BLOCKS:-}" != 8 && "${GRAPH_BUCKET:-}" != 1024 ]]''',
        }.items():
            exe = self.root / name
            exe.write_text("#!/usr/bin/env bash\n" + body + "\n")
            exe.chmod(0o755)

    def screen(self, *args):
        return subprocess.run(["bash", "tools/phase1_knob_screen.sh", "--run", "--out", "out", *args],
                              cwd=self.root, env=dict(HOME=str(self.root), PATH=f"{self.root}:{os.environ['PATH']}"),
                              timeout=15, capture_output=True, text=True)

    def test_invalid_input_does_not_stop(self):
        for args in (("--image", "pinned"), ("--profile", "turbo"),
                     ("--profile", "turbo", "--image", "missing")):
            self.assertNotEqual(self.screen("baseline", *args).returncode, 0)
        self.assertFalse((self.root / "trace").exists())

    def test_isolated_restarts_and_recovery(self):
        result = self.screen("--profile", "turbo", "--image", "pinned",
                             "roce-blocks-8", "graph-bucket-512")
        self.assertEqual(result.returncode, 1, result.stderr)
        trace = (self.root / "trace").read_text().splitlines()
        self.assertEqual(trace[::2], ["stop"]*4)
        self.assertEqual(trace[1::2], ["turbo 0 default default", "turbo 0 default 8",
                                        "turbo 1 512 default", "turbo 1 default default"])
        self.assertIn("roce-blocks-8\tfailed", (self.root / "out/status.tsv").read_text())

    def test_stage2_isolates_cases_and_restores_workspace_assets(self):
        result = self.screen("--profile", "sprint", "--image", "pinned", "stage2")
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = (self.root / "trace").read_text().splitlines()[1::2]
        self.assertEqual([line.split()[1] for line in trace], ["0", "0", "0", "0", "1", "1"])
        status = (self.root / "out/status.tsv").read_text()
        for name in ("prefill-even-2048", "admit-coalesce-2", "admit-coalesce-5", "pf-16k"):
            self.assertIn(name, status)

    def test_explicit_keep_last(self):
        result = self.screen("--profile", "strict", "--image", "pinned", "--keep-last", "graph-bucket-512")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / "trace").read_text().splitlines()[-1], "strict 1 512 default")


if __name__ == "__main__":
    unittest.main()
