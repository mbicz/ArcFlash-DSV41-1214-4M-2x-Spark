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
    X3LD_EPI="1", COEF_LATE="0", ATTN_WRITE="1", ATTN_WRITE_FEW="1", ROUTER_WIDE="1",
    ROUTER_ROUND="1", ROUTER_OWN="1", IX_WP_KERNEL="0", SEARCH_FIRST="0", ENDING_FIRST="1",
    DS_HEAD2="1", PLAN_DRAW="1", ENGRAM_CPU="auto", ENGRAM_SPIN_US="5000", SHORT_JOIN="1",
    KV_SPLIT="1", KV_MIRROR="16384", POOL_TOKENS="4194304", SESSION_DISK="0", SESSION_REWIND="0",
    PREFILL_DECODE_ROWS="128", PREFILL_SHARE="0.50", BATCH_SHORT="2048", ADMIT_COALESCE_MS="3",
    ROCE_CPU="18", NCCL_MAX_NCHANNELS="8", SERVE_DIP_GIB="1.2",
)


WAVE_WINNERS = ("SHARED16_COMBINE", "SHARED16_DUAL", "PF_QK", "PF_TABLE", "PF_PIPE",
                "PF_ENGRAM_REUSE", "STREAM_LAYOUT", "GM_FIXED", "CED_DRAFT_VALID", "CED_DEVICE",
                "CED_FINAL", "CED_DEVICE_WAYS", "CED_REPLAY_IMAGE", "CED_CHAT",
                "DENSE_PDL", "QKV_COLS", "ENGRAM_X8_TP", "KV_BULK_PREFIX",
                "LIN3", "X3LD_ISSUE", "DS_HEAD2_WIDE3", "X3LD_T8", "X3LD_MIX8")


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

    def engine(self, **env):
        return self.bash("-euc", 'source scripts/config.sh; check_session_fairness; check_session_disk_knobs; check_prefill_rows; '
                         'dsv41_engine_env args; printf "%s\n" "${args[@]}"', **env).splitlines()

    def test_wave_defaults_and_individual_rollback(self):
        # In WAVE_WINNERS order.
        expected = {
            "quality":    (1, 1, 2, 1, 2, 2, 4, 1, 1, 1, 1, 4, 1, 2, 1, 1, 0, 1, 1, 1, 1, 1, 1),
            "rb-quality": (1, 1, 2, 1, 2, 2, 4, 1, 1, 1, 1, 4, 1, 2, 1, 1, 0, 1, 1, 1, 1, 1, 1),
            "turbo":      (0, 0, 2, 1, 2, 2, 4, 0, 1, 1, 1, 4, 1, 2, 1, 1, 1, 1, 1, 1, 0, 1, 1),
            "sprint":     (0, 0, 2, 1, 2, 0, 4, 0, 1, 1, 1, 4, 1, 2, 1, 1, 1, 0, 1, 1, 0, 1, 1),
            "balanced":   (0, 0, 2, 1, 2, 2, 4, 0, 1, 1, 1, 4, 1, 2, 1, 1, 0, 1, 1, 1, 0, 1, 1),
            "strict":     (0, 0, 2, 1, 2, 2, 4, 0, 1, 1, 1, 4, 1, 2, 1, 1, 0, 1, 1, 1, 0, 1, 1),
        }
        cascades = {
            "SHARED16_COMBINE": ("SHARED16_COMBINE", "SHARED16_DUAL"),
            "PF_QK": ("PF_QK", "PF_TABLE", "PF_PIPE"),
            "PF_TABLE": ("PF_TABLE", "PF_PIPE"),
            "CED_DRAFT_VALID": ("CED_DRAFT_VALID", "CED_DEVICE", "CED_FINAL", "CED_DEVICE_WAYS", "CED_CHAT"),
            "CED_DEVICE": ("CED_DEVICE", "CED_FINAL", "CED_DEVICE_WAYS", "CED_CHAT"),
            "X3LD_ISSUE": ("X3LD_ISSUE", "X3LD_T8", "X3LD_MIX8"),
            "X3LD_T8": ("X3LD_T8", "X3LD_MIX8"),
        }
        flags = tuple(f"TF_DSV41_{k}=" for k in WAVE_WINNERS)
        off_val = lambda k: "1" if k == "CED_DEVICE_WAYS" else "0"
        for profile, values in expected.items():
            with self.subTest(profile=profile):
                args = self.engine(PROFILE=profile)
                active = [k + str(v) for k, v in zip(flags, values) if v]
                self.assertCountEqual([a for a in args if a.startswith(flags)], active)
                for prefix in ("", "TF_DSV41_"):
                    off = self.engine(PROFILE=profile, **{prefix + k: off_val(k) for k in WAVE_WINNERS})
                    self.assertEqual(off, [a for a in args if not a.startswith(flags)])
                    for k in WAVE_WINNERS:
                        disabled = cascades.get(k, (k,))
                        removed = tuple(f"TF_DSV41_{key}=" for key in disabled)
                        self.assertEqual(self.engine(PROFILE=profile, **{prefix + k: off_val(k)}),
                                         [a for a in args if not a.startswith(removed)])

    def test_wave_overrides_and_aliases(self):
        for prefix in ("", "TF_DSV41_"):
            settings = dict(DS_HEAD2_WIDE3="1", X3LD_T8="1", PF_QK="1")
            args = self.engine(PROFILE="turbo", DS_HEAD2_MAX_ROWS="40",
                               **{prefix + k: v for k, v in settings.items()})
            for k, v in settings.items():
                self.assertEqual(args.count(f"TF_DSV41_{k}={v}"), 1)
        for overrides in (dict(DS_HEAD2="0"), dict(DS_HEAD2_MAX_ROWS="16")):
            args = self.engine(PROFILE="quality", **overrides)
            self.assertFalse(any(a.startswith("TF_DSV41_DS_HEAD2_WIDE3=") for a in args))
        args = self.engine(PROFILE="quality", X3LD_ISSUE="0", TF_DSV41_X3LD_ISSUE="1")
        self.assertFalse(any(a.startswith(("TF_DSV41_X3LD_ISSUE=", "TF_DSV41_X3LD_T8=", "TF_DSV41_X3LD_MIX8=")) for a in args))
        args = self.engine(PROFILE="quality", TF_DSV41_X3LD_T8="1", X3LD_T8="0", TF_DSV41_PF_QK="1", PF_QK="2")
        self.assertFalse(any(a.startswith(("TF_DSV41_X3LD_T8=", "TF_DSV41_X3LD_MIX8=")) for a in args))
        self.assertEqual(args.count("TF_DSV41_PF_QK=2"), 1)
        self.assertIn("TF_DSV41_SESSION_RAM_MIB=128", args)

    def test_ced_layout_fallbacks(self):
        def check(options, device, compact):
            args = self.engine(PROFILE="quality", **options)
            keys = ("CED_DEVICE", "CED_CHAT", "CED_FINAL", "CED_DEVICE_WAYS", "CED_REPLAY_IMAGE")
            enabled = [f"TF_DSV41_{k}=" for k in keys]
            want = ["1", "2", "1", "4"] if device else [None] * 4
            want.append("1" if compact else None)
            for prefix, value in zip(enabled, want):
                self.assertEqual([a for a in args if a.startswith(prefix)],
                                 [prefix + value] if value else [], options)
            for key, allowed in (("CED_DEVICE", device), ("CED_REPLAY_IMAGE", compact)):
                if not allowed:
                    for prefix in ("", "TF_DSV41_"):
                        with self.assertRaises(subprocess.CalledProcessError):
                            self.engine(PROFILE="quality", **options, **{prefix + key: "1"})

        check(dict(PARALLEL="1", SESSION_SLOTS="0"), True, True)
        for slots in range(1, 17):
            with self.subTest(slots=slots):
                check(dict(PARALLEL=str(slots)), True, True)
        for slots in ("0", "01", "17", "32"):
            check(dict(PARALLEL=slots), False, True)
        for knobs in (dict(DRAFTS="0"), dict(PREFILL_MODE="full"), dict(SESSIONS="0"),
                      dict(PARALLEL="8", SESSION_SLOTS="0")):
            check(knobs, False, False)
        for knobs in (dict(PREFILL_PIECES="0"),
                      dict(CED_DRAFT_VALID="0"), dict(TF_DSV41_CED_DRAFT_VALID="0")):
            check(knobs, False, True)

    def test_ced_slot_and_bank_limits(self):
        for slots in ("2", "4", "9", "16"):
            for prefix in ("", "TF_DSV41_"):
                cfg = dict(PROFILE="quality", PARALLEL=slots)
                args = self.engine(**cfg, **{prefix + "CED_DEVICE_WAYS": "8"})
                self.assertIn("TF_DSV41_SLOTS=" + slots, args)
                self.assertIn("TF_DSV41_CED_DEVICE_WAYS=8", args)
                old = self.engine(**cfg, **{prefix + "CED_DEVICE": "0"})
                self.assertEqual([x for x in old if x.startswith("TF_DSV41_CED_")],
                                 [x for x in args if x.startswith(("TF_DSV41_CED_DRAFT_VALID=",
                                                                  "TF_DSV41_CED_REPLAY_IMAGE="))])
                with self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**cfg, **{prefix + "CED_DEVICE_WAYS": "9"})

        for override in ("SLOTS=8", "DRAFTS=0", "SESSIONS=0", "SESSION_SLOTS=0",
                         "PREFILL=full", "PREFILL_PIECES=0"):
            with self.subTest(override=override), self.assertRaises(subprocess.CalledProcessError):
                self.engine(PROFILE="quality", PARALLEL="16", EXTRA_TF_ENV="TF_DSV41_" + override)
        self.engine(PROFILE="quality", PARALLEL="16", EXTRA_TF_ENV="TF_DSV41_SLOTS=16")

    def test_wave_prerequisites(self):
        for key, overrides in (
                ("ENGRAM_X8_TP", dict(ENGRAM_X8="0")), ("PF_QK", dict(ATTN_PF_CUDA="0", ENC_CQSP64="0")),
                ("LIN3", dict(LIN2="0")), ("LIN3", dict(LIN2="3")), ("X3LD_ISSUE", dict(X3LD_EPI="0")),
                ("KV_BULK_PREFIX", dict(KV_SPLIT="0")), ("KV_BULK_PREFIX", dict(KV_SPLIT_COMPACT="0")),
                ("KV_BULK_PREFIX", dict(KV_SPLIT_DEDUP="0")), ("KV_BULK_PREFIX", dict(ROCE_CHUNKED_KB="64")),
                ("KV_BULK_PREFIX", dict(ROCE_BULK="0")), ("KV_BULK_PREFIX", dict(COMM_BACKEND="nccl"))):
            with self.subTest(key=key, overrides=overrides):
                args = self.engine(PROFILE="turbo", **overrides)
                self.assertFalse(any(a.startswith(f"TF_DSV41_{key}=") for a in args))
                with self.assertRaises(subprocess.CalledProcessError):
                    self.engine(PROFILE="turbo", **overrides, **{key: "1"})
        for bad in (
                dict(DS_HEAD2_WIDE3="1", DS_HEAD2="0"),
                dict(X3LD_T8="1", X3LD_ISSUE="0"), dict(X3LD_T8="1", X3LD_EPI="0"),
                dict(EXTRA_TF_ENV="TF_DSV41_X3LD_T8=1")):
            with self.subTest(bad=bad), self.assertRaises(subprocess.CalledProcessError):
                self.engine(PROFILE="quality", **bad)
        for k in WAVE_WINNERS:
            bad_hi = "9" if k == "CED_DEVICE_WAYS" else "6" if k == "STREAM_LAYOUT" else "4" if k == "PF_ENGRAM_REUSE" else "3" if k in ("PF_QK", "PF_PIPE", "CED_CHAT") else "2"
            bad_vals = ("-1", "0", "01", "9", "a", "1+1", bad_hi) if k == "CED_DEVICE_WAYS" else ("-1", "01", "9", "a", "1+1", bad_hi)
            for value in bad_vals:
                with self.subTest(key=k, value=value), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(PROFILE="quality", **{k: value})

    def test_switch_resets_wave_aliases(self):
        local = self.root / "scripts/local.sh"
        local.write_text("PROFILE=quality\nPORT=9000\n" + "".join(
            f"export {k}=0\nTF_DSV41_{k}=1\n" for k in WAVE_WINNERS))
        self.bash("scripts/switch.sh", "strict", "--no-restart")
        self.assertEqual(local.read_text(), "PROFILE=strict\nPORT=9000\n")

    def test_v140_runtime_opt_ins(self):
        expected_by_profile = {
            "turbo": dict(DS_HEAD2_MAX_ROWS="16", LIN2_ROT="1", THINKING_MAX_PCT="0", GRAPHS_PRIME="1"),
            "quality": dict(DS_HEAD2_MAX_ROWS="40", LIN2_ROT="1", THINKING_MAX_PCT="0", GRAPHS_PRIME="1"),
            "rb-quality": dict(DS_HEAD2_MAX_ROWS="40", LIN2_ROT="1", THINKING_MAX_PCT="0", GRAPHS_PRIME="1"),
            "sprint": dict(DS_HEAD2_MAX_ROWS="16", LIN2_ROT="1", THINKING_MAX_PCT="0", GRAPHS_PRIME="0"),
            "balanced": dict(DS_HEAD2_MAX_ROWS="16", LIN2_ROT="0", THINKING_MAX_PCT="0", GRAPHS_PRIME="0"),
            "strict": dict(DS_HEAD2_MAX_ROWS="16", LIN2_ROT="0", THINKING_MAX_PCT="0", GRAPHS_PRIME="0"),
        }
        for profile, defaults in expected_by_profile.items():
            args = self.engine(PROFILE=profile)
            for key, value in defaults.items():
                prefix = f"TF_DSV41_{key}="
                self.assertEqual([a for a in args if a.startswith(prefix)], [prefix + value], profile)
        for prefix in ("", "TF_DSV41_"):
            for rows, pct in (("20", "1"), ("40", "50"), ("64", "95")):
                overrides = dict(DS_HEAD2_MAX_ROWS=rows, LIN2_ROT="1", THINKING_MAX_PCT=pct, GRAPHS_PRIME="1")
                args = self.engine(**{prefix + k: v for k, v in overrides.items()})
                for key, value in overrides.items():
                    self.assertEqual(args.count(f"TF_DSV41_{key}={value}"), 1)
            for key, bad in {"DS_HEAD2_MAX_ROWS": ("0", "15", "65", "x"),
                             "LIN2_ROT": ("-1", "2", "yes"),
                             "GRAPHS_PRIME": ("-1", "2", "yes", "01"),
                             "THINKING_MAX_PCT": ("-1", "96", "50.5", "abc", "4294967296")}.items():
                for value in bad:
                    with self.subTest(key=key, value=value), self.assertRaises(subprocess.CalledProcessError):
                        self.engine(**{prefix + key: value})

    def test_wave2_defaults_and_precedence(self):
        keys = ("HYBRID_FULL_HISTORY", "ENC_CQSP64", "ENC_CQSP64_START")
        flags = tuple(f"TF_DSV41_{key}=" for key in keys)
        expected_by_profile = {
            "turbo": ["TF_DSV41_HYBRID_FULL_HISTORY=1", "TF_DSV41_ENC_CQSP64=2"],
            "quality": ["TF_DSV41_HYBRID_FULL_HISTORY=1", "TF_DSV41_ENC_CQSP64=2", "TF_DSV41_ENC_CQSP64_START=4"],
            "rb-quality": ["TF_DSV41_HYBRID_FULL_HISTORY=1", "TF_DSV41_ENC_CQSP64=2", "TF_DSV41_ENC_CQSP64_START=4"],
            "sprint": ["TF_DSV41_ENC_CQSP64=2"],
            "balanced": [],
            "strict": [],
        }
        for profile, expected in expected_by_profile.items():
            args = self.engine(PROFILE=profile)
            self.assertCountEqual([arg for arg in args if arg.startswith(flags)], expected, profile)
        self.assertEqual(self.engine(PROFILE="balanced"),
                         self.engine(PROFILE="balanced", HYBRID_FULL_HISTORY="0", TF_DSV41_HYBRID_FULL_HISTORY="1",
                                     ENC_CQSP64="0", TF_DSV41_ENC_CQSP64="2", ENC_CQSP64_START="4"))
        for prefix in ("", "TF_DSV41_"):
            for mode, start in (("1", "0"), ("2", "4"), ("2", "19")):
                overrides = dict(HYBRID_FULL_HISTORY="1", ENC_CQSP64=mode, ENC_CQSP64_START=start)
                args = self.engine(PROFILE="balanced", **{prefix + k: v for k, v in overrides.items()})
                expected = [f"TF_DSV41_{k}={v}" for k, v in overrides.items() if v != "0"]
                self.assertCountEqual([arg for arg in args if arg.startswith(flags)], expected)

    def test_compact_tiles_default_precedence_and_opt_in(self):
        flag = "TF_DSV41_X3LD_COMPACT_TILES"
        for profile in ("turbo", "quality", "rb-quality", "balanced", "strict", "sprint"):
            base_default = "1" if profile in ("turbo", "quality", "rb-quality", "sprint") else "0"
            for overrides, expected in (({}, base_default), ({flag: "1"}, "1"), ({"X3LD_COMPACT_TILES": "1"}, "1"),
                                        ({"X3LD_COMPACT_TILES": "0", flag: "1"}, "0")):
                args = self.engine(PROFILE=profile, **overrides)
                self.assertEqual([v for v in args if v.startswith(flag + "=")], [flag + "=" + expected], profile)

    def test_wave2_rejects_invalid_overrides(self):
        for prefix in ("", "TF_DSV41_"):
            for key, bad in {"HYBRID_FULL_HISTORY": ("yes", "-1", "01", "2"),
                             "X3LD_COMPACT_TILES": ("2", "-1", "01", "on"),
                             "ENC_CQSP64": ("3", "-1", "02", "on"),
                             "ENC_CQSP64_START": ("20", "-1", "04", "1.5", "4294967296")}.items():
                for value in bad:
                    with self.subTest(key=key, value=value), self.assertRaises(subprocess.CalledProcessError):
                        self.engine(**{prefix + key: value})

    def test_switch_resets_v140_runtime_overrides_and_keeps_build(self):
        local = self.root / "scripts/local.sh"
        build = "CUDA_135=1\n"
        runtime = ("DS_HEAD2_MAX_ROWS", "LIN2_ROT", "THINKING_MAX_PCT", "GRAPHS_PRIME",
                   "HYBRID_FULL_HISTORY", "ENC_CQSP64", "ENC_CQSP64_START", "X3LD_COMPACT_TILES")
        local.write_text("PROFILE=sprint\n" + build +
                         "".join(f"{k}=old\nexport TF_DSV41_{k}=old\n" for k in runtime))
        self.bash("scripts/switch.sh", "quality", "--no-restart")
        self.assertEqual(local.read_text(), "PROFILE=quality\n" + build)

    def test_quickwins_defaults_and_limits(self):
        defaults = self.engine()
        self.assertIn("TF_DSV41_PF_8K=1", defaults)
        self.assertIn("TF_DSV41_PREFILL_EVEN_ROWS=2048", defaults)
        self.assertFalse(any(x.startswith("TF_DSV41_PF_16K=") for x in defaults))
        self.assertFalse(any(x.startswith("TF_DSV41_PREFILL_EVEN_ROWS=") for x in self.engine(PROFILE="quality")))
        args = self.engine(PREFILL_EVEN_ROWS="16256", TF_DSV41_ADMIT_COALESCE_MS="50")
        self.assertIn("TF_DSV41_PREFILL_EVEN_ROWS=16256", args)
        self.assertIn("TF_DSV41_ADMIT_COALESCE_MS=50", args)
        for key, values in {"PREFILL_EVEN_ROWS": ("1", "16272", "-16", "x"),
                            "ADMIT_COALESCE_MS": ("51", "1.5", "-1", "x")}.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**{key: value})

    def test_written_attention_cap_is_opt_in(self):
        name = "TF_DSV41_ATTN_WR_MAX_ROWS"
        self.assertFalse(any(a.startswith(name + "=") for a in self.engine()))
        for key in ("ATTN_WR_MAX_ROWS", name):
            for value in ("32", "48", "64"):
                self.assertEqual(self.engine(**{key: value}).count(f"{name}={value}"), 1)
            for value in ("31", "65", "abc"):
                with self.subTest(key=key, value=value), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**{key: value})

    def test_concurrent_prefill_defaults_and_turbo_overrides(self):
        for profile, rows, share in (("turbo", "8064", "0.95"), ("sprint", "8064", "0.95"),
                                     ("quality", "4096", "0.92"), ("rb-quality", "128", "0.50")):
            args = self.engine(PROFILE=profile)
            self.assertEqual(args.count("TF_DSV41_PREFILL_DECODE_ROWS=" + rows), 1, profile)
            self.assertEqual(args.count("TF_DSV41_PREFILL_SHARE=" + share), 1, profile)
        for prefix in ("", "TF_DSV41_"):
            args = self.engine(PROFILE="turbo", **{prefix + "PREFILL_DECODE_ROWS": "2048",
                                                   prefix + "PREFILL_SHARE": "0.80"})
            self.assertEqual(args.count("TF_DSV41_PREFILL_DECODE_ROWS=2048"), 1)
            self.assertEqual(args.count("TF_DSV41_PREFILL_SHARE=0.80"), 1)

    def test_v130_profile_defaults_and_overrides(self):
        graphs = {"sprint": "48", "turbo": "32", "quality": "48", "rb-quality": "48"}
        coalesce = {"sprint": "3", "turbo": "3", "quality": "3", "rb-quality": "3"}
        for profile in ("quality", "rb-quality", "turbo", "sprint"):
            fast = profile in ("turbo", "sprint")
            is_sprint = profile == "sprint"
            args = self.engine(PROFILE=profile)
            expected = dict(SESSION_MIN="512", ADMIT_COALESCE_MS=coalesce[profile], L2PF_ROWS="32",
                            GRAPHS_MAX=graphs[profile], PF_WS_FLOOR_GIB="3.2" if fast else "1.4",
                            MHC_PF_FP8_COMM="1" if fast else "0",
                            PREFILL_ROWS="16256" if is_sprint else "8064")
            if is_sprint:
                expected["PF_16K"] = "1"
                expected["PF_16K_MEMORY_OK"] = "1"
            else:
                expected["PF_8K"] = "1"
            for key, value in expected.items():
                name = "TF_DSV41_" + key + "="
                self.assertEqual([a for a in args if a.startswith(name)], [name + value], profile)
            if not is_sprint:
                self.assertNotIn("TF_DSV41_PF_16K=1", args)
            self.assertEqual([a for a in args if a.startswith("TF_DSV41_EXPERT_TOPP=")],
                             ["TF_DSV41_EXPERT_TOPP=0.85"] if fast else [])
            for prefix in ("", "TF_DSV41_"):
                overrides = dict(SESSION_MIN="256", ADMIT_COALESCE_MS="5", L2PF_ROWS="16",
                                 GRAPHS_MAX="8", PF_WS_FLOOR_GIB="3.6", MHC_PF_FP8_COMM="0" if fast else "1")
                args = self.engine(PROFILE=profile, **{prefix + k: v for k, v in overrides.items()})
                for key, value in overrides.items():
                    self.assertEqual(args.count(f"TF_DSV41_{key}={value}"), 1, profile)
        self.assertIn("TF_DSV41_PF_WS_FLOOR_GIB=2.8", self.engine(PROFILE="quality", FLOOR_HARD_GIB="2.8"))
        for profile in ("balanced", "strict"):
            args = self.engine(PROFILE=profile)
            for key in ("SESSION_MIN", "ADMIT_COALESCE_MS", "L2PF_ROWS"):
                self.assertFalse(any(a.startswith("TF_DSV41_" + key + "=") for a in args))

    def test_async_parks_follow_the_disk_tier(self):
        key = "TF_DSV41_SESSION_ASYNC"
        for profile in ("turbo", "quality", "balanced", "strict", "rb-quality", "sprint"):
            with self.subTest(profile=profile):
                disk = profile not in ("rb-quality", "sprint")
                args = self.engine(PROFILE=profile)
                self.assertEqual([v for v in args if v.startswith(key + "=")], [key + "=1"] if disk else [])
                self.assertEqual("TF_DSV41_SESSION_DISK=/sessions" in args, disk)
                self.assertFalse(any("SESSION_DISK_KEEP" in v for v in args))
                if not disk:
                    self.assertEqual(args, self.engine(PROFILE=profile, SESSION_ASYNC="1"))
                    self.assertEqual(args, self.engine(PROFILE=profile, TF_DSV41_SESSION_ASYNC="1"))
                    self.assertEqual(args, self.engine(PROFILE=profile, EXTRA_TF_ENV=key + "=1"))
                    self.assertIn(key + "=1", self.engine(PROFILE=profile, SESSION_DISK="1"))
        for name in ("SESSION_ASYNC", key):
            for value in ("0", "1"):
                args = self.engine(SESSION_DISK="1", **{name: value})
                self.assertEqual([v for v in args if v.startswith(key + "=")], [key + "=" + value])
                self.assertFalse(any(v.startswith(key + "=") for v in self.engine(SESSION_DISK="0", **{name: value})))
            for bad in ("true", "01", "-1", "2"):
                with self.subTest(name=name, bad=bad), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**{name: bad})
        self.assertEqual(self.engine(SESSION_ASYNC="0", TF_DSV41_SESSION_ASYNC="1"), self.engine(SESSION_ASYNC="0"))

    def test_session_reserve_and_solo_prefill(self):
        floor = "TF_DSV41_SESSION_DISK_FLOOR_GIB"
        owe = "TF_DSV41_PREFILL_OWE_ALONE"
        for profile in ("quality", "rb-quality", "turbo", "sprint", "balanced", "strict"):
            args = self.engine(PROFILE=profile)
            self.assertEqual([x for x in args if x.startswith(owe + "=")], [owe + "=0"], profile)
            self.assertFalse(any(x.startswith(floor + "=") for x in args))
            self.assertEqual(args.count("TF_DSV41_LIN2=1"), 1)
        for prefix in ("", "TF_DSV41_"):
            for value in ("0", "12.5", "17179869183"):
                overrides = {prefix + "SESSION_DISK_FLOOR_GIB": value, prefix + "PREFILL_OWE_ALONE": "1"}
                args = self.engine(SESSION_DISK="1", **overrides)
                self.assertEqual(args.count(f"{floor}={value}"), 1)
                self.assertEqual(args.count(owe + "=1"), 1)
                off = self.engine(SESSION_DISK="0", **overrides)
                self.assertFalse(any(x.startswith(floor + "=") for x in off))
            for key, values in {"SESSION_DISK_FLOOR_GIB": ("-1", "nan", "inf", "17179869184"),
                                "PREFILL_OWE_ALONE": ("2", "true", "-1")}.items():
                for bad in values:
                    with self.subTest(key=key, value=bad), self.assertRaises(subprocess.CalledProcessError):
                        self.engine(**{prefix + key: bad})

    def test_switch_clears_preset_settings_but_preserves_cache_retention(self):
        local = self.root / "scripts/local.sh"
        keys = ("SESSION_MIN", "ADMIT_COALESCE_MS", "L2PF_ROWS", "GRAPHS_MAX", "PF_WS_FLOOR_GIB",
                "MHC_PF_FP8_COMM", "PF_EXPERT_TOPP", "FORESPARK_BLEND", "FORESPARK_HOST_MS", "ATTN_WR_MAX_ROWS",
                "PREFILL_DECODE_ROWS", "PREFILL_SHARE", "PREFILL_OWE_ALONE", "SESSION_DISK_FLOOR_GIB",
                "ENGRAM_OWN_PF", "SESSION_ASYNC")
        local.write_text("PROFILE=sprint\nPORT=9000\nSESSION_DISK_KEEP=3\n" + "".join(
            f"{key}=1\nexport TF_DSV41_{key}=1\n" for key in keys))
        self.bash("scripts/switch.sh", "quality", "--no-restart")
        self.assertEqual(local.read_text(), "PROFILE=quality\nPORT=9000\nSESSION_DISK_KEEP=3\n")

    def test_engram_owned_prefill_is_opt_in_and_independent_of_x8(self):
        key = "TF_DSV41_ENGRAM_OWN_PF"
        for profile in ("turbo", "quality", "rb-quality", "sprint", "balanced", "strict"):
            fast = profile in ("turbo", "sprint")
            default = self.engine(PROFILE=profile)
            if fast:
                self.assertIn(key + "=1", default)
                self.assertIn("TF_DSV41_ENGRAM_X8=1", default)
            else:
                self.assertFalse(any(k.startswith((key + "=", "TF_DSV41_ENGRAM_X8=")) for k in default))
            for name in ("ENGRAM_OWN_PF", key):
                enabled = self.engine(PROFILE=profile, **{name: "1"})
                self.assertEqual(enabled.count(key + "=1"), 1)
                disabled = self.engine(PROFILE=profile, **{name: "0"})
                self.assertFalse(any(k.startswith(key + "=") for k in disabled))
        self.assertEqual(self.engine(ENGRAM_OWN_PF="0", TF_DSV41_ENGRAM_OWN_PF="1"), self.engine(ENGRAM_OWN_PF="0"))
        self.assertIn("TF_DSV41_ENGRAM_X8=1", self.engine(PROFILE="quality", ENGRAM_X8="1", ENGRAM_OWN_PF="1"))
        for name in ("ENGRAM_OWN_PF", key):
            for value in ("2", "-1", "true", "01"):
                with self.subTest(name=name, value=value), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**{name: value})

    def test_calibration_cache_is_per_profile_and_model(self):
        # CALIB_FILE requires an existing table. Fresh boots must still be able to measure.
        seen = set()
        for profile in ("turbo", "quality", "rb-quality", "sprint", "balanced", "strict"):
            for model in ("pack-a", "pack-b"):
                args = self.engine(PROFILE=profile, MODEL_NAME=model)
                dirs = [arg for arg in args if arg.startswith("TF_DSV41_CALIB_DIR=")]
                self.assertEqual(dirs, [f"TF_DSV41_CALIB_DIR=/cache/calib-zig/{profile}/{model}"])
                self.assertNotIn(dirs[0], seen)
                seen.add(dirs[0])
                self.assertFalse(any(arg.startswith("TF_DSV41_CALIB_FILE=") for arg in args))
                self.assertIn("TF_DSV41_CALIB=" + ("measure" if profile == "sprint" else "zig"), args)

    def test_calibration_file_override_survives_switch(self):
        key = "TF_DSV41_CALIB_FILE"
        path = "/cache/fixed.json"
        for name in ("CALIB_FILE", key):
            args = self.engine(PROFILE="sprint", **{name: path})
            self.assertEqual([arg for arg in args if arg.startswith(key + "=")], [key + "=" + path])
        local = self.root / "scripts/local.sh"
        local.write_text(f"PROFILE=turbo\nCALIB_FILE={path}\n")
        self.bash("scripts/switch.sh", "quality", "--no-restart")
        args = self.engine(TF_DSV41_CALIB_FILE="/cache/other.json", MODEL_NAME="pack-a")
        self.assertIn(key + "=" + path, args)
        self.assertIn("TF_DSV41_CALIB_DIR=/cache/calib-zig/quality/pack-a", args)

    def test_prefill_pruning_requires_separate_opt_in(self):
        name = "TF_DSV41_PF_EXPERT_TOPP"
        for profile in ("quality", "rb-quality", "turbo", "sprint"):
            defaults = self.engine(PROFILE=profile)
            self.assertFalse(any(arg.startswith(name + "=") for arg in defaults))
            on = self.engine(PROFILE=profile, PF_EXPERT_TOPP="0.85")
            self.assertEqual(on.count(name + "=0.85"), 1)
            self.assertEqual([arg for arg in on if not arg.startswith(name + "=")], defaults)
        for key in ("PF_EXPERT_TOPP", name):
            for value in ("0.0", ".85", "1"):
                self.assertIn(name + "=" + value, self.engine(**{key: value}))
            for bad in ("-1", "0.1", "0.5", "1.01", "NaN", "inf", "auto"):
                with self.subTest(key=key, value=bad), self.assertRaises(subprocess.CalledProcessError):
                    self.engine(**{key: bad})

    def test_forespark_pricing(self):
        for prefix in ("", "TF_DSV41_"):
            args = self.engine(**{prefix + "FORESPARK_BLEND": "0.35", prefix + "FORESPARK_HOST_MS": "0.75"})
            for key in ("FORESPARK_BLEND=0.35", "FORESPARK_HOST_MS=0.75"):
                self.assertEqual(args.count("TF_DSV41_" + key), 1)

    def test_encoder_phase_profile_is_opt_in(self):
        name = "TF_DSV41_PF_PHASE_PROFILE"
        self.assertFalse(any(arg.startswith(name + "=") for arg in self.engine()))
        for key in ("PF_PHASE_PROFILE", name):
            self.assertEqual(self.engine(**{key: "1"}).count(name + "=1"), 1)
            with self.assertRaises(subprocess.CalledProcessError):
                self.engine(**{key: "2"})

    def test_workspace_requires_consent_and_exclusive_rows(self):
        opts = dict(PF_16K="1", PF_16K_MEMORY_OK="1")
        args = self.engine(**opts)
        for value in ("PF_16K=1", "PF_16K_MEMORY_OK=1", "PREFILL_CHUNK=16256", "PREFILL_ROWS=16256"):
            self.assertEqual(args.count("TF_DSV41_" + value), 1)
        self.assertNotIn("TF_DSV41_PF_8K=1", args)
        for bad in (dict(PF_16K_MEMORY_OK="0"), dict(PF_4K="1"), dict(PF_8K="1"),
                    dict(PREFILL_ROWS="8064"), dict(PREFILL_CHUNK="16384"), dict(PF_16K="2")):
            with self.subTest(bad=bad), self.assertRaises(subprocess.CalledProcessError):
                self.engine(**{**opts, **bad})

    def test_switch_resets_workspace_and_screen_overrides(self):
        local = self.root / "scripts/local.sh"
        local.write_text("PROFILE=sprint\nPF_16K=1\nPF_16K_MEMORY_OK=1\nPREFILL_CHUNK=16256\n"
                         "PREFILL_ROWS=16256\nPREFILL_EVEN_ROWS=2048\nADMIT_COALESCE_MS=5\nPF_PHASE_PROFILE=1\nCUDA_135=1\n")
        self.bash("scripts/switch.sh", "turbo", "--no-restart")
        self.assertEqual(local.read_text(), "PROFILE=turbo\nCUDA_135=1\n")

    def test_toolkit_opt_in_and_driver_floor(self):
        zig = self.root / "zig"
        (zig / "patches-upstream").mkdir(parents=True)
        (zig / "patches-upstream/0001.patch").touch()
        (zig / "pfdense-table.json").touch()
        shutil.copy2(ROOT / "zig/Dockerfile", zig)
        cmd = 'source scripts/config.sh; echo "$CUDA_TOOLKIT_TAG"; image_hash'
        default = self.bash("-euc", cmd)
        self.assertEqual(default, self.bash("-euc", cmd, CUDA_135="0"))
        selected = self.bash("-euc", cmd, CUDA_135="1")
        self.assertEqual(selected.splitlines()[0], "13.5.79")
        self.assertNotEqual(default.splitlines()[1], selected.splitlines()[1])
        self.assertEqual(default.splitlines()[0], "13.0")
        for output in (default, selected):
            self.assertRegex(output.splitlines()[1], r"^[0-9a-f]{12}$")
        for bad in (dict(CUDA_135="2"), dict(CUDA_135="1", CUDA_TOOLKIT_TAG="latest")):
            with self.assertRaises(subprocess.CalledProcessError):
                self.bash("-euc", cmd, **bad)
        self.bash("-euc", "source scripts/config.sh; cuda_driver_ok 595.91.07; cuda_driver_ok 596.1.0")
        for version in ("595.91.06", "594.99.99", "unknown", ""):
            with self.assertRaises(subprocess.CalledProcessError):
                self.bash("-euc", 'source scripts/config.sh; cuda_driver_ok "$1"', "driver", version)

    def test_toolkit_prepare_args_and_driver_check(self):
        prepare = (ROOT / "scripts/prepare.sh").read_text()
        self.assertIn('docker build "${nocache[@]}" "${toolkit_args[@]}"', prepare)
        start = prepare.index("toolkit_args=()")
        block = prepare[start:prepare.index("\ndetect_links\n", start)]
        cmd = r'''
            source scripts/config.sh
            nvidia-smi() { echo "$HEAD_DRIVER"; }
            worker() { echo "$PEER_DRIVER"; }
        ''' + block + '\necho "${toolkit_args[*]}"'
        stock = dict(HEAD_DRIVER="580.196.07", PEER_DRIVER="580.196.07")
        self.assertEqual(self.bash("-euc", cmd, **stock).strip(), "")
        pinned = dict(stock, CUDA_135="1", HEAD_DRIVER="595.91.07", PEER_DRIVER="595.91.07")
        args = "--build-arg TOOLKIT_STAGE=cuda135 --build-arg CUDA_TOOLKIT_TAG=13.5.79"
        self.assertEqual(self.bash("-euc", cmd, **pinned).strip(), args)
        for driver in ("HEAD_DRIVER", "PEER_DRIVER"):
            with self.assertRaises(subprocess.CalledProcessError):
                self.bash("-euc", cmd, **{**pinned, driver: "580.196.07"})

    def test_quality_engram_auto_by_checkpoint_format(self):
        plain_dir = self.root / "plain-model"
        plain_dir.mkdir()
        (plain_dir / "model.safetensors.index.json").write_text(
            '{"weight_map":{"layers.1.engram.wkv.weight":"a.safetensors","layers.14.engram.wkv.weight":"b.safetensors"}}'
        )
        exl3_dir = self.root / "exl3-model"
        exl3_dir.mkdir()
        (exl3_dir / "model.safetensors.index.json").write_text(
            '{"weight_map":{"layers.1.engram.wkv.trellis":"a.safetensors","layers.1.engram.wkv.suh":"a.safetensors"}}'
        )
        fp8_dir = self.root / "fp8-model"
        fp8_dir.mkdir()
        (fp8_dir / "model.safetensors.index.json").write_text(
            '{"weight_map":{"layers.1.engram.wkv.weight":"a.safetensors","layers.1.engram.wkv.scale":"a.safetensors"}}'
        )

        # Plain-BF16 engram.wkv (Mia 2.92bpw / Plus-Ten 2.8bpw): auto-enables bit-exact X8 + TP shard + own prefill
        # while keeping quality's fidelity and memory guardrails intact.
        plain = self.engine(PROFILE="quality", MODEL_DIR=str(plain_dir))
        for flag in (
            "TF_DSV41_ENGRAM_X8=1",
            "TF_DSV41_ENGRAM_X8_TP=1",
            "TF_DSV41_ENGRAM_OWN_PF=1",
            "TF_DSV41_MHC_PF_FP8_COMM=0",
            "TF_DSV41_ENC_CQSP64_START=4",
            "TF_DSV41_PREFILL_DECODE_ROWS=4096",
            "TF_DSV41_PREFILL_SHARE=0.92",
        ):
            self.assertIn(flag, plain)
        self.assertFalse(any(a.startswith("TF_DSV41_EXPERT_TOPP=") for a in plain))

        # EXL3 (BeastLlama 3.00bpw), FP8, and absent index stay off (zero change to BeastLlama quality).
        for model_dir in (str(exl3_dir), str(fp8_dir), str(self.root / "missing-model")):
            args = self.engine(PROFILE="quality", MODEL_DIR=model_dir)
            for flag in ("TF_DSV41_ENGRAM_X8=1", "TF_DSV41_ENGRAM_X8_TP=1", "TF_DSV41_ENGRAM_OWN_PF=1"):
                self.assertNotIn(flag, args, model_dir)

        # rb-quality stays unchanged even on a plain-BF16 checkpoint.
        rb = self.engine(PROFILE="rb-quality", MODEL_DIR=str(plain_dir))
        for flag in ("TF_DSV41_ENGRAM_X8=1", "TF_DSV41_ENGRAM_X8_TP=1", "TF_DSV41_ENGRAM_OWN_PF=1"):
            self.assertNotIn(flag, rb)

        # Explicit overrides always beat auto on a plain-BF16 checkpoint.
        off = self.engine(PROFILE="quality", MODEL_DIR=str(plain_dir), ENGRAM_X8="0", ENGRAM_OWN_PF="0")
        for flag in ("TF_DSV41_ENGRAM_X8=1", "TF_DSV41_ENGRAM_X8_TP=1", "TF_DSV41_ENGRAM_OWN_PF=1"):
            self.assertNotIn(flag, off)
        no_tp = self.engine(PROFILE="quality", MODEL_DIR=str(plain_dir), ENGRAM_X8_TP="0")
        self.assertIn("TF_DSV41_ENGRAM_X8=1", no_tp)
        self.assertNotIn("TF_DSV41_ENGRAM_X8_TP=1", no_tp)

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
