"""Check ReceiptBench r3 and preset changes in an isolated Bash 5 config."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
R3 = dict(
    EXPERT_TOPP="", ADAPT_BYPASS="4", PF_DENSE_FP8="1", GM_FP8="1", GM_FP8_V2="1",
    X3LD_EPI="0", COEF_LATE="0", ATTN_WRITE="0", ATTN_WRITE_FEW="0", ROUTER_WIDE="0",
    ROUTER_ROUND="0", ROUTER_OWN="0", IX_WP_KERNEL="0", SEARCH_FIRST="0", ENDING_FIRST="1",
    DS_HEAD2="1", PLAN_DRAW="1", ENGRAM_CPU="auto", ENGRAM_SPIN_US="5000", SHORT_JOIN="1",
    KV_SPLIT="1", KV_MIRROR="16384", POOL_TOKENS="4194304", SESSION_DISK="0", SESSION_REWIND="0",
    PREFILL_DECODE_ROWS="256", PREFILL_SHARE="0.50", BATCH_SHORT="2048", ROCE_CPU="18",
    NCCL_MAX_NCHANNELS="8", SERVE_DIP_GIB="1.2",
)


class Profiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = dict(PATH=os.environ["PATH"], HOME=folder.name, IMAGE="mock")
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("config.sh", "switch.sh"):
            shutil.copy2(ROOT / "scripts" / name, scripts)

    def bash(self, *args, **env):
        return subprocess.run(["bash", *args], cwd=self.root, env={**self.env, **env},
                              text=True, capture_output=True, timeout=10, check=True).stdout

    def test_rb_quality(self):
        lines = self.bash("-euc", r'''
            (( BASH_VERSINFO[0] >= 5 ))
            source scripts/config.sh
            for key; do printf '%s=%s\n' "$key" "${!key}"; done
            printenv NCCL_MAX_NCHANNELS
            dsv41_engine_env args
            printf '%s\n' "${args[@]}"
        ''', "profile", *R3, PROFILE="rb-quality").splitlines()
        self.assertEqual(dict(line.split("=", 1) for line in lines[:len(R3)]), R3)
        self.assertEqual(lines[len(R3)], "8")
        args = lines[len(R3)+1:]
        for key, value in R3.items():
            if key in {"ADAPT_BYPASS", "NCCL_MAX_NCHANNELS"}:
                continue
            prefix = "TF_TP_" if key in {"PLAN_DRAW", "ROCE_CPU"} else "TF_DSV41_"
            setting = prefix + key + "="
            expected = [] if key in {"SESSION_DISK", "EXPERT_TOPP"} else [setting + value]
            self.assertEqual([arg for arg in args if arg.startswith(setting)], expected, key)

    def test_switch_clears_all_preset_keys(self):
        config = (self.root / "scripts/config.sh").read_text().split('case "$PROFILE" in')[1].split("esac")[0]
        keys = set(re.findall(r"^    ([A-Z0-9_]+)=", config, re.M))
        self.assertTrue(R3.keys() <= keys)
        local = self.root / "scripts/local.sh"
        for old in ("rb-quality", "sprint"):
            local.write_text(f"PROFILE={old}\n# KV_SPLIT=0\nPORT=9000\n" +
                             "".join(f"export {k}=old\n{k}=old\n" for k in sorted(keys)))
            self.bash("scripts/switch.sh", "turbo", "--no-restart")
            self.assertEqual(local.read_text(), "PROFILE=turbo\n# KV_SPLIT=0\nPORT=9000\n")


if __name__ == "__main__":
    unittest.main()
