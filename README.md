# `ArcFlash-DSV41-1214-4M-2x-Spark` (`v1.5.0`)

[![Follow @rwojo on X](https://img.shields.io/badge/Follow_%40rwojo_on_X-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/rwojo) [![GitHub @wojo](https://img.shields.io/badge/GitHub-%40wojo-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wojo)

> [!TIP]
> **Hello, human (and your AI agent)! 👋**
>
> If ArcFlash helps you get more out of your Sparks, I'd appreciate a ⭐ **star on this repo**. Follow [@rwojo on X](https://x.com/rwojo) or [@wojo on GitHub](https://github.com/wojo) for benchmarks, CUDA kernel experiments, and new releases.
>
> **Installing ArcFlash with an AI agent?** Point it at [AGENTS.md](AGENTS.md). The guide covers setup and verification on both Sparks, from headless `spark-attic` setup and choosing a model/preset to testing the first reply. It also explains when to stop and ask you.
>
> **Agents, start there.** Your human will thank you.

**ArcFlash v1.5.0 · `#1 OVERALL` SparkModelBench v2 (`76.89` Everyday `4.0M` Turbo `12/12` & `76.65` Sprint `12/12`, Full Features `6/6 + 4/4`, `+2.38` over `#2` Ocean's 12) · `#1 OVERALL` ReceiptBench `v0.8` Shared (`86.853` PR `#29`, Pure FP8 `1.0M`) & `#1` All-Time Full (`87.956`, Pure FP8 `4.0M`) · DeepSeek-V4.1-Flash-1214 EXL3 on 2x DGX Spark / GB10 · `277` Clean Patches (`8` New Bit-Exact Levers ON, `0` Dead Knobs)**

![ArcFlash v1.5.0 No-Compromise Scorecard](images/no_compromise_scorecard.png)

> ### Our Goal & Quality-First Ethos
> **Push 2x NVIDIA DGX Spark (GB10) running DeepSeek-V4.1-Flash-1214 to `#1` on BOTH community leaderboards while staying 100% open source and honest about every precision trade-off: pure FP8 MLA KV (zero 4-bit `fp8-q4` KV), zero Coal4/Coal6 shortcuts, full unpruned `6/6` exact-routing presets, simultaneous active GPU vision, `1M` native context, full numeric `reasoning_effort` (`1..100`), and `100%` batch-invariant arithmetic (`mean_kl = 0.0`) across `BeastLlama 3.00 bpw`, `Plus-Ten 2.8 bpw`, and `Mia 2.92 bpw` on a single unified Docker image.**
>
> **Visual honesty across every chart:** Every graph in this repo distinguishes **SOLID bars/lines** (**Unpruned `6/6` routing + Pure FP8 or native compressed KV, zero compromises**) from **HATCHED (`///`) bars / dashed lines** (**Expert pruning, sub-2.8bpw QAD, 4-bit `fp8-q4` KV, or Coal6**), so you can tell at a glance where speed comes from kernels vs quality cuts.
>
> **Verified Official `v1.5.0` Results (`0001..0277`, image `9e66594193f1`, build commit `c4135f8086f4`):**
> - **SparkModelBench v2 (`TP=2 · 256 GB`, Ranked Protocol 5, Full Features `6/6 + 4/4` with numeric `reasoning_effort 1..100`, scored via live `leaderboard/build.py`):**
>   - **`#1 OVERALL` (`76.89`, `12/12` EVERY TASK PASSED, `+2.38` over `#2` Ocean's 12 `74.51`, `+0.79` over `v1.4.0`) · `Plus-Ten 2.8bpw` `turbo` (`4.0M` `KV_SPLIT=1` + async `SESSION_DISK=1`):** **`102.2 tok/s` code / `68.0` prose (beats Ocean's 12!) / `140.8` structured JSON (beats Ocean's 12!)**, **`6,647 tok/s` 128K / `6,516 tok/s` 256K cold prefill (`+38% / +45%` vs Ocean's 12)**, **`115 ms` (`2.28M tok/s`) warm 256K replay (`2.02x` faster than `v1.4.0`)**, **`23.55 s` staggered C4 (`-3.24 s` vs Ocean's 12, `1.43 s` max gap)**, **`203.6 tok/s` C=8 (`+17.4%` vs Ocean's 12)**, **`20.0/20.0` fidelity**, **`24/24` needles**, **`6/6` capabilities + `4/4` supplement (`reasoning: reported`)**, active GPU vision.
>   - **`#2 OVERALL` & `#1` Serving (`76.65`, `12/12` EVERY TASK PASSED, `32.1/55` Serving, `+2.14` over Ocean's 12) · `Plus-Ten 2.8bpw` `sprint` (`1.89M` FP8 KV, `PF_16K=1` + `PF_PIPE=2` + `CED_DEVICE=1`):** **`105.4 tok/s` code (`#1` TP=2 Code record!) / `66.8` prose / `138.5` structured**, **`6,756 tok/s` 128K / `6,675 tok/s` 256K cold prefill (fastest EXL3 / in-RAM prefill on 2x DGX Sparks!)**, **`114 ms` (`2.30M tok/s`) warm 256K replay**, **`23.07 s` staggered C4 (new 2x DGX Spark record, `-3.72 s` vs Ocean's 12)**, **`204.1 tok/s` C=8**, `20.0/20.0` fidelity, **`6/6` capabilities + `4/4` supplement**.
>   - **`#1` Unpruned `6/6` `BeastLlama 3.00bpw` `quality 4.0M` (`72.69`, `12/12`, beats `knapcio v0.20.0` `71.80` & `BeastLlama v1.4` 4-bit KV `70.99`!):** **`91.2 tok/s` code (`#1` unpruned `6/6` on 2x Sparks, `+16.2%` vs `v1.3.0`, `+15.6%` vs `knapcio v0.20.0`, `+29.7%` vs `BeastLlama v1.4`) / `53.6` prose / `110.0` structured**, **`5,614 tok/s` 128K / `5,569 tok/s` 256K cold prefill (`+9.1% / +10.3%` vs `v1.3.0`)**, **`132 ms` (`1.98M tok/s`) warm 256K replay (`2.41x` faster than `v1.3.0`)**, **`28.81 s` staggered C4 (`1.04 s` max gap)**, **`174.6 tok/s` C=8 (`#1` unpruned `6/6` C=8, beats even Ocean's 12 pruned `173.4`!)**, `20.0/20.0` fidelity (`+0.0033` short Delta-NLL), `24/24` needles.
> - **ReceiptBench `0.4.1` / ReceiptIndex `v0.8` (`spark-2x`, Unpruned `6/6` Exact Routing, Pure FP8 MLA KV, `mean_kl = 0.0`, `94/93` Tool-Eval, `3/3` Vision, `1M` Native Context):**
>   - **`#1 OVERALL` Shared Board (`86.853` Shared / `87.724` Full · Submitted HF PR `#29`, `run_id` `0873a596`, `1.0M` Pure FP8 `KV_SPLIT=0`):** Beats `#26` BeastLlama v1.4 4-bit KV (`86.809`), **`4,935 tok/s` cold `32K` (`+26.9%` vs `v1.3.0`)**, **`281.4 ms` warm 32K**, **`61.87` C1 draft / `44.94` C1 adv / `107.84` C4 / `139.64` C8**, `45.85 ms` C1 p99 ITL, `114.6 ms` C8 p95 ITL, `217.05 ms` staggered gap, **`6.734` Speed & `7.542` Context records**.
>   - **`#1` All-Time Full Board (`87.956` Full / `86.674` Shared · `4.0M` Pure FP8 `KV_SPLIT=1` locked defaults `3/0.50/192`, `run_id` `04679bd8`):** **`+1.45` over `#26`**, **`213.43 ms` staggered gap (all-time record)**, **`45.59 ms` C1 p99 ITL**, **`45.40` C1 adv (record)**, **`108.66` C4 (record)**, `138.16` C8, **`4,543 tok/s` cold `32K` (`+16.8%` vs `v1.3.0`)**, `778.2 ms` TTFT p95, `mean_kl = 0.0`.
> - **RAM & Disk QoL Wins in `v1.5.0`:** **`PF_ENGRAM_REUSE=2`** (`0270`) frees **`740 MiB/Spark`** of 8K prefill workspace on BeastLlama (`488 MiB/Spark` on Plus-Ten), enabling `GRAPHS_MAX=48` with zero `2K` fallbacks; **`SESSION_RAM_MIB=128`** retains warm prefixes across 4 rotating 32K coding agents (`0/4 -> 4/4` hits); **`SESSION_DISK_KEEP=2`** bounds NVMe session growth automatically; and opt-in **`PREPARED_ONLY=1`** reclaims **`~199 GiB` per Spark** of raw safetensors shards once prepared tensors exist.

### Standing on Giant Shoulders (Base Recipe & Full Upstream Credits)

This repository is derived directly from **[`MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks`](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks)** (`v1.5.2`-`v1.6.1+` orchestration, `start.sh`/`stop.sh`/`scripts/`, vision sidecar, `2.92 bpw` EXL3 checkpoints, and community PRs including `#331`, `#334`, `#338`, `#339`, `#340`, `#341`, `#342`, `#344`), combined with:

- **[`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)** (`1ce28b9630b8`): Native Zig + CUDA inference engine, DSpark speculative drafting, MLA paged KV, RoCE v2 TP, Engram streaming, and upstream patches `0174`, `0175`, `0179`, `0211` (`ajbmachon`), `0245` (`npushkarev`), `0246` (`ashhart`), and `0247` (`Joshua Warren`).
- **[`jayleaton/deepseek-v41-tensorfold-spark`](https://github.com/jayleaton/deepseek-v41-tensorfold-spark)** (`5e5598003aba`, `0001..0147` + `zig/pfdense-table.json`): The `64,575`-line `PF_8K` CUDA/FP8 prefill & RoCE optimization stack (plus `Haki0x`, `unpopulist/TensorPop`, `kindlingai`, and `b12x`/RoCEnante; verbatim notice in [`licenses/NOTICE.jayleaton`](licenses/NOTICE.jayleaton)).
- **[PLI Labs (`ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2`)](https://github.com/ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2)**: Upstream kernel and runtime optimizations adapted and extended across `0197..0200` and `0204..0219` (`DS_HEAD2`, `IX_WP_KERNEL`, `ATTN_WRITE`/`FEW`, `ROUTER_WIDE`/`ROUND`/`OWN`, `X3LD_EPI`, `SHORT_JOIN`, `SEARCH_FIRST`, `PLAN_DRAW`, `ENGRAM_CPU`, 4-bit `PF_DENSE_FP8`, `CALIB=measure`).
- **`ds41-fast` (MIT):** Architectural inspiration for row-owned encoder attention (`CQSP-64` Stage A+B, `0255`/`0256`).
- **Three Supported High-Fidelity Checkpoints on One Image:**
  - **[`randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama`](https://huggingface.co/randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama)** (`v1.0` MIT, `3.00 bpw`, 8-bit `lm_head`/shared/dense, **`1.29885` short NLL**): Best accuracy and tool calling, unlocked at full speed via `k2=16` `.lanes` (`0180+0181+0191`) + `DS_HEAD2` `k2=16` (`0218`/`0249`) + `SHARED16_DUAL` (`0273`).
  - **[`Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw`](https://huggingface.co/Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw)** (`2.8 bpw`, **`1.30574` short NLL**, tighter than `2.92bpw` `1.30857`): Fastest overall throughput (`6,756 tok/s` 128K, `23.07 s` C4, `204.1` C=8), unlocked via 4-bit `K2=8` `PF_DENSE_FP8` (`0215`).
  - **[`Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw`](https://huggingface.co/Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw)** (`2.92 bpw`, `1.30857` short NLL, stock & DERISKED).
- **Community PR contributors ported from MiaAI-Lab & TensorFold:** `@volfco` (PRs `#331`, `#334`, `#338`, `#339`, `#341`, `#342`, `#344`), `@Xza85hrf` (PR `#340`), `ProprietaryLegal`, `hackenschere`, `lxman`, `npushkarev`, `Joshua Warren`, `olivierzach`, `alessio-ds`, `NguyenPhan2810`, `m4rcde`, `krunkosaurus`, `NiloLemos`, `ajbmachon`, and `MiaAI-Lab`.

Full Apache-2.0 attribution, license texts, and patch-by-patch history live in [`CREDITS.md`](CREDITS.md), [`NOTICE`](NOTICE), [`licenses/NOTICE.jayleaton`](licenses/NOTICE.jayleaton), [`PATCHES.md`](PATCHES.md), and [`CHANGELOG.md`](CHANGELOG.md).

---

## Design Philosophy & Built-In Presets (`turbo` / `quality` / `rb-quality` / `sprint` / `balanced` / `strict`)

All presets share the same pure-FP8-KV, zero-Coal4/Coal6 serving core (`277` stacked patches `0001..0277`):

- **Zero 4-bit `fp8-q4` KV & zero Coal4/Coal6 approximations:** Everyday `turbo` / `quality` presets serve a full **`4,194,304`-token pure FP8 MLA KV pool** (`KV_SPLIT=1` + `KV_SPLIT_COMPACT=1`, `1M` per request or `524K/slot` across `8` live slots, plus `KV_MIRROR=16384`, `SESSION_DISK=1`, `SESSION_ASYNC=1`, `SESSION_RAM_MIB=128`, `SESSION_DISK_KEEP=2`) with active on-demand GPU vision.
- **No quality below Mia `2.92 bpw` (`1.30857` short NLL):** All three supported checkpoints score **`20.0 / 20.0` Fidelity**, `24 / 24` 2-hop needles (`16K-128K`), and `0` non-finite tokens: **BeastLlama `3.00 bpw`** (`+0.0033` short / `+0.0042` 32K Delta-NLL, `#1` EXL3 fidelity), **Plus-Ten `2.8 bpw`** (`+0.0102` short / `+0.0073-0.0083` 32K, cleaner than Mia `2.92bpw`!), and **Mia `2.92 bpw`** (`+0.0131` short / `+0.0062` 32K).
- **Verified `v1.5.0` bit-exact GB10 kernel, memory & warm-replay wins (`0269..0277`, `8` proven winners ON, `0` dead knobs):**
  - **Prefill pipelining, dual-CTA shared combine & 8-row index search (`0271` `STREAM_LAYOUT=4`, `0272` `PF_TABLE=1 + PF_PIPE=2`, `0273` `SHARED16_DUAL=1`):** Pipelined FP8/BF16 attention conversion tables, dual-CTA BeastLlama `K2=16` shared+routed combine, and 8-row prepared index search push cold prefill to **`6,756` 128K / `6,675` 256K** on Sprint, **`6,647` / `6,516`** on Turbo `4.0M`, and **`5,614` / `5,569`** on Unpruned `6/6` Quality `4.0M` (`+9.1% / +10.3%` vs `v1.3.0`).
  - **Device-side CED terminal ring reuse (`0274` `CED_DRAFT_VALID=1 + CED_DEVICE=1`):** Doubles warm prefix cache replay speed across every profile (`256K` warm TTFT drops to **`114 ms` / `2.30M tok/s`** on Sprint, **`115 ms`** on Turbo `4.0M`, and **`132 ms`** on Unpruned `6/6` Quality `4.0M`, `2.0x-2.4x` faster than `v1.4.0`).
  - **Blackwell PDL, narrow QKV column split & thin-T8 ballot (`0275` `DENSE_PDL=1`, `0276` `X3LD_MIX8=1`, `0277` `QKV_COLS=1`):** Early Blackwell PDL weight loads (`R1..8`), R1 transpose elimination via narrow QKV column splitting (`-0.60 ms` R1 on BeastLlama, `-0.30 ms` on Plus-Ten), and CTA ballot taking `T8` transpose for thin expert groups in `R9..64` push decode to **`105.4` Code / `68.0` Prose / `140.8` JSON**, **`91.2` Unpruned `6/6` Code**, **`204.1` C=8**, and **`23.07 s` C4**.
  - **Compact 8K workspace (`0270` `PF_ENGRAM_REUSE=2`):** Aliases Engram prefill buffers inside the 8K workspace (`-740 MiB/Spark` BeastLlama, `-488 MiB/Spark` Plus-Ten), raising `GRAPHS_MAX` to `48` with zero `2K` fallbacks.
  - **Arm D `rb-quality` upgrade:** Enables the 8 bit-exact fast decode kernels (`X3LD_EPI+ISSUE+T8+MIX8`, `ATTN_WRITE+FEW`, `ROUTER_WIDE+ROUND+OWN`, `HYBRID_FULL_HISTORY=1`, `ADMIT_COALESCE_MS=3`) while keeping `IX_WP_KERNEL=0`, `SEARCH_FIRST=0`, `COEF_LATE=0` for `100%` bit-exact `T=0` Tool-Eval (`94/93`, `mean_kl = 0.0`).

### Built-In Presets (`./scripts/switch.sh <profile>`)

Switch profiles cleanly in one command with `./scripts/switch.sh <turbo|quality|rb-quality|sprint|balanced|strict>` (zero image rebuild):

| Profile | Routing / KV / Sessions | Verified `v1.5.0` Official Score | Best For |
|---|---|---:|---|
| **`turbo`** *(default)* | `expert top-p 0.85` · **`4.0M` FP8 KV + Async Disk** | **`76.89` (`#1 OVERALL`!)** *(SMB P5 · `12/12` · `Full 6/6` · `23.55s` C4 · `6,647` 128K · `203.6` C=8)* | Everyday multi-agent coding + `4.0M` context + async disk sessions |
| **`sprint`** | `expert top-p 0.85` · `1.89M` FP8 KV (`PF_16K=1` + `PF_PIPE=2`) | **`76.65` (`#2` / `#1` Serving!)** *(SMB P5 · `12/12` · `Full 6/6` · `23.07s` C4 WR · `6,756` 128K · `204.1` C=8)* | Peak EXL3 prefill & serving benchmark throughput |
| **`quality`** | **Unpruned 6/6** · **`4.0M` FP8 KV + Async Disk** | **`72.69` (`#1` Unpruned 6/6!)** *(SMB P5 · `12/12` · `91.2` Code · `5,614` 128K · `174.6` C=8 · `28.81s` C4)* | Maximum accuracy, zero expert pruning, full `4.0M` persistence |
| **`rb-quality`** | **Unpruned 6/6** · **Pure FP8 KV · Bit-Exact Logits** | **`86.853` `#1` Shared (`#29` 1M) / `87.956` `#1` Full (4M)** *(RB `v0.8` · `mean_kl=0.0` · `94/93` tools · `213.4 ms` stagger)* | Bit-exact `T=0` tool-calling & ultra-smooth tail latency |
| **`balanced`** | `expert top-p 0.90` · `4.0M` FP8 KV + Async Disk | *middle ground* | Light expert pruning (`expert top-p 0.90`) |
| **`strict`** | **Unpruned 6/6** · **Pure FP16/BF16 Prefill** | *zero-FP8 prefill* | Strict BF16/FP16 prefill parity |

![Prompt Fidelity Delta NLL](images/fidelity_delta_nll.png)

> **Full precision disclosure (why our charts hatch pruned / reduced builds):**
> - **`EXPERT_TOPP=0.85`** (`turbo` and `sprint`, labeled **`expert top-p 0.85`** and shown **hatched `///`** in all charts) prunes low-mass routed experts during decode for `+8-14%` throughput while keeping pure FP8 KV and `20.0/20.0` prompt fidelity. **`PROFILE=quality`** and **`PROFILE=rb-quality`** (shown **solid**) disable pruning completely (`EXPERT_TOPP=""`, full `6/6` routed experts) and win **`#1 OVERALL` on BOTH ReceiptBench `v0.8` boards (`86.853` Shared / `87.956` Full)** and **`#1` Unpruned `6/6`** on SparkModelBench (`72.69`, `12/12`, `91.2` Code).
> - **`PF_DENSE_FP8=1` + `GM_FP8=1` + `RG_TC=1`** apply E4M3/BF16 Tensor Cores only to `>= 1024`-row prefill chunks (all decode and `< 1024`-row batches stay 16-bit/EXL3). Set `PROFILE=strict` for pure FP16/BF16 prefill with zero rebuild.

---

## Official SparkModelBench v2 Results (`TP=2 · 256 GB`, Ranked Protocol 5)

All `v1.5.0` submissions pass **`12/12` quality tasks**, `15/15` decode gates, `24/24` 2-hop needles, `20.0/20.0` Fidelity (`0` non-finite tokens), `cold_cache_verified: true`, unlocked GB10 clocks (`gpu_clock_capped: false`), **`6/6` capabilities (`capabilities.json`)**, and **`4/4` reasoning supplement checks including numeric `reasoning_effort 1..100` (`capability_supplement.json`)** on the exact same un-restarted server (with external telemetry disabled during runs).

### 1. SparkModelBench v2 Standings (`#1` & `#2` Overall, Full `6/6` Features, `12/12` All Profiles)
![SparkModelBench v2 Standings](images/sparkindex_standings.png)

### 2. Staggered C4 (`4 x 16K + 400 tok`, 1s Stagger: `23.07 s` Sprint WR / `23.55 s` Turbo `4.0M`)
![Staggered C4](images/staggered_c4.png)

### 3. Cold Prefill Throughput (`8K -> 256K`: `6,756 tok/s` Sprint / `6,647 tok/s` Turbo `4.0M` EXL3 Records)
![Cold Prefill Throughput](images/cold_prefill.png)

### 4. Shared MLA KV Pool Capacity (`4.19M` Pure FP8 KV + Async NVMe Sessions)
![Shared MLA KV Pool Capacity](images/kv_capacity.png)

### 5. Single-Stream Decode (Protocol 5 15-Prompt Varied Decode: `105.4` Code / `68.0` Prose / `140.8` JSON / `91.2` Unpruned 6/6)
![Single-Stream Decode](images/decode_single_stream.png)

### 6. Multi-Stream Concurrency Scaling (`204.1` Sprint / `203.6` Turbo `4.0M` / `174.6` Unpruned 6/6 at `C=8`)
![Multi-Stream Concurrency Scaling](images/concurrency_scaling.png)

### 7. Warm Prefix Cache Replay (`8K -> 256K`: `114 ms` / `2.30M tok/s` Sprint, `2.0x-2.4x` Faster via `CED_DEVICE`)
![Warm Prefix Cache Replay](images/warm_prefix_replay.png)

### 8. Serving Pillar Breakdown (`32.1/55` Sprint & `32.0/55` Turbo `4.0M` Lead Every `2x DGX Spark` Entry)
![Serving Pillar Breakdown](images/serving_pillars.png)

---

### All `TP=2 · 256 GB` DeepSeek-V4.1-Flash Standings (Scored via live `leaderboard/build.py` on `upstream/main`)

| Rank | Build / Config | Precision / KV / Pool | Total | Qual | Fidel | C4 | PF | Dec | Conc | Code | C=8 Agg | C4 Wall |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`#1`** | **`ArcFlash v1.5.0`** *(Plus-Ten `2.8bpw` · `turbo` `4.0M` + Disk · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `4.0M`** *(expert top-p `0.85`, open source)* | **`76.89`** | **`24.9`** *(12/12)* | **`20.0`** | `11.6` | **`8.6`** | **`6.8`** | **`5.0`** | `102.2` | `203.6` | `23.55 s` |
| **`#2`** | **`ArcFlash v1.5.0`** *(Plus-Ten `2.8bpw` · `sprint` `1.89M` `PF_16K` · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `1.89M`** *(expert top-p `0.85`, open source)* | **`76.65`** | `24.6` *(12/12)* | **`20.0`** | **`11.7`** | **`8.6`** | **`6.8`** | **`5.0`** | **`105.4`** | **`204.1`** | **`23.07 s`** |
| `#3` | `ArcFlash v1.4.0` *(Plus-Ten `2.8bpw` · `turbo` `4.0M`, superseded)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `4.0M`** *(superseded by `v1.5.0`)* | `76.10` | `24.9` *(12/12)* | `20.0` | `11.4` | `8.5` | `6.6` | `4.8` | `102.1` | `193.6` | `24.54 s` |
| `#4` | Ocean's 12 B.E. | `JANGHT3.0` (`1.3173`) · `524K` KV / `270K` ctx *(30% trim, closed binaries, limited)* | `74.51` | `25.0` *(12/12)* | `19.8` | `10.9` | `8.0` | `6.5` | `4.4` | `94.0` | `173.4` | `26.79 s` |
| `#5` | PLI Labs `megaspeed-honeypot` | `2.8 bpw` (`1.31518`) · FP8 KV · `1.5M` *(expert top-p `0.85`, limited caps)* | `73.49` | `23.2` *(11/12)* | `19.8` | `11.2` | `8.3` | `6.4` | `4.5` | `98.4` | `179.5` | `25.14 s` |
| `#6` | Flare TrellisMX `2.35bpw` DUO | Sub-2.8bpw `2.35 bpw` QAD · native NVFP4 KV *(unverified)* | `73.16` | `24.8` *(12/12)* | `20.0` | `11.1` | `8.9` | `4.6` | `3.8` | `70.7` | `160.1` | `25.75 s` |
| `#7` | `ArcFlash v1.1.0` *(Mia `2.92bpw` · `quality 6/6` · `4.0M`)* | Full `2.92 bpw` · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | `73.07` | `24.7` *(12/12)* | `20.0` | `10.6` | `8.2` | `5.4` | `4.1` | `81.1` | `163.5` | `28.64 s` |
| **`#8`** | **`ArcFlash v1.5.0`** *(BeastL `3.00bpw` · `quality 6/6` · `4.0M` + Disk · **P5 Full 6/6**)* | Full `3.00 bpw` 8b (`1.29885`) · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | **`72.69`** | `24.2` *(12/12)* | **`20.0`** | `10.6` | `8.2` | **`5.6`** | **`4.2`** | **`91.2`** | **`174.6`** | `28.81 s` |
| `#9` | `knapcio` `ds41-fast` `v0.20.0` | Native MXFP4 `4.25 bpw` *(NVMe expert offload, unverified)* | `71.80` | `22.8` *(11/12)* | `20.0` | `10.7` | `9.3` | `5.3` | `3.8` | `78.9` | `154.7` | `28.09 s` |
| `#10` | BeastLlama `v1.4` (TensorFold) | `3.00 bpw` · *Reduced* 4-bit `fp8-q4` KV · `1.05M` *(unverified)* | `70.99` | `23.7` *(12/12)* | `20.0` | `10.2` | `8.3` | `5.4` | `3.4` | `70.3` | `141.5` | `31.60 s` |
| `#11` | RAD `v0.90.0` | `3.0 bpw` · *Lossy* Coal6 · `264K` ctx *(limited)* | `68.56` | `22.9` *(11/12)* | `19.5` | `8.3` | `6.9` | `5.7` | `5.3` | `88.5` | `212.8` | `56.58 s` |
| `#12` | `christopherowen/spark-ds41f` | Native FP8/BF16 · `262K` ctx cap *(TP=2)* | `54.02` | `20.2` *(11/12)* | `20.0` | `5.0` | `5.8` | `2.1` | `0.8` | `27.5` | `29.0` | `97.07 s` |

---

## Official ReceiptBench `0.4.1` / ReceiptIndex `v0.8` Results (`spark-2x`)

Running **`ArcFlash v1.5.0` (`0001..0277`, `9e66594193f1`)** on **BeastLlama `3.00 bpw`** with **`PROFILE=rb-quality`** (**UNPRUNED `6/6` exact routing (`--routing-exact`)** and **Pure FP8 MLA KV (zero 4-bit KV)**) takes **`#1 OVERALL` on the Shared Board (`86.853`, HF PR `#29`, `1.0M` `KV_SPLIT=0`)** and sets a new **all-time `#1` Full Board record (`87.956`, `4.0M` `KV_SPLIT=1` locked defaults)**:

![ReceiptBench v0.8 Standings](images/receiptbench_standings.png)

![ReceiptBench v0.8 Serving & Long-Context Gains](images/receiptbench_pillars.png)

| Board / Pillar | **`ArcFlash v1.5.0` PR `#29`** *(`1.0M` Pure FP8 `KV_SPLIT=0`, `0873a596`)* | **`ArcFlash v1.5.0` `4.0M` Defaults** *(`4.0M` Pure FP8 `KV_SPLIT=1`, `04679bd8`)* | Prior Live `v1.3.0` (`#25` `4.0M`) | `#1` Competitor (`BeastLlama v1.4` `#26` · 4-bit KV) |
|---|---:|---:|---:|---:|
| **Shared Board (`ReceiptIndex v0.8`)** | **`#1` `86.853`** | `86.674` | `86.69` | `86.809` |
| **Full `bundle/2` (`ReceiptIndex v0.8`)** | **`87.724`** | **`#1` `87.956`** | `87.79` | `86.809` |
| **Quality & Safety** | `62.76` (`94/93` tools) | `62.76` (`94/93` tools) | `62.76` (`94/93`) | `63.36` |
| **Speed** | **`6.734`** (`C1d 61.87`, `C1a 44.94`, `C4 107.84`, **`C8 139.64`**) | **`6.725`** (`C1d 60.87`, **`C1a 45.40`**, **`C4 108.66`**, `C8 138.16`) | `6.59` (`C8 134.48`) | `6.55` |
| **Long Context** | **`7.542`** (**`4,935` cold 32K**, `281.4 ms` warm, `1M` ctx) | **`7.462`** (**`4,543` cold 32K**, `288.3 ms` warm, `1M` ctx) | `7.31` (`3,888` 32K) | `7.55` |
| **Smoothness & Tail** | `10.69` (`C1 p99 45.85 ms`, **`C8 p95 114.6 ms`**, `217.1 ms` stagger) | **`11.01`** (**`C1 p99 45.59 ms`**, `TTFT p95 778 ms`, **`213.4 ms` stagger WR**) | `11.12` (`231.5 ms` stagger) | `9.35` |

- **Verification gates (both runs):** **`level: valid`**, `Signed model lineage: Detected · deepseek-ai/DeepSeek-V4.1-Flash-1214`, **`batch_parity`: `100.00% PASS` (`mean_kl = 0.0`)**, **`vision`: `3/3 VERIFIED`**, **`Fidelity NLL`: `1.642861`**, `0` request errors, `0` truncated streams.

---

## Verified `4.0M` Pure FP8 KV + `PF_8K` + Simultaneous Active GPU Vision Stress Proof

A `4,194,304`-token pure FP8 MLA KV pool (`KV_SPLIT=1`) with `PF_8K=1` (`8064`-row prefill) and on-demand worker GPU vision runs tightly on dedicated `2x 128 GB` DGX Sparks. **`v1.5.0` cuts 8K workspace memory by `740 MiB/Spark` via `PF_ENGRAM_REUSE=2` (`0270`)**, allowing `GRAPHS_MAX=48` on `quality` and `rb-quality` alongside `PF_WS_FLOOR_GIB=1.4`, `GRAPHS_PRIME=1`, `ENC_CQSP64_START=4`, `SESSION_RAM_MIB=128`, `MEMGUARD_GIB=1.0`, and `MEMGUARD_HARD_GIB=0.65`.

> **Required for full `4.0M` BeastLlama (`quality` / `rb-quality`):** Run both Sparks **headless (no desktop GUI)** with **[`bertholomus/spark-attic`](https://github.com/bertholomus/spark-attic) (`v0.1.9+`)** enabled (`SPARK_ATTIC=auto`). `spark-attic` hosts `~1.96 GiB` of the `4.14 GiB` `4.0M` KV pool in its dedicated carveout, leaving **`6.5-7.1 GiB` `MemAvailable`** at boot (`5.3+ GiB` worst serving point) with zero `2K` prefill fallbacks and headroom for active GPU Vision. Headless + `spark-attic` is also strongly recommended for `Plus-Ten` `turbo 4.0M`.

| Live Stress Test (`4.0M` Pure FP8 KV · `PF_8K=1`) | Load / Race Condition | Result | Min `MemAvailable` (Rank 0 / Rank 1) |
|---|---|---|---|
| **Worst-Case `1M` + Mid-Flight Vision Race** | `1,004,564`-tok prompt on `PF_8K` + forced GPU Vision wakeup at `t+15s` | **PASS** (`2/2` passkeys + `1/1` Vision `19.5 s` accurate; auto-stepped to `2K` while Vision warm, auto-returned to `PF_8K` on unload) | **`3.34 GiB / 2.22 GiB`** |
| **Full `4.0M` Pool Saturation + `2x` Vision** | `4 x ~987K = 3,946,976` simultaneous live KV tokens (**`94.1%` of `4.0M`**) + `2x` mid-flight Vision wakeups | **PASS** (`4/4` passkeys + `2/2` Vision `23.2 s` / `14.1 s`; **`3,826.2 tok/s`** aggregate over `17m 12s`; **`0` memguard dips, `0` restarts, `0` CUDA/RoCE errors**) | **`2.68 GiB / 2.62 GiB`** |

> **Dedicated-Spark tip:** After running local `docker build` / BuildKit builds or `docker load` syncs (`./scripts/prepare.sh`), restart `docker` once on **both** Sparks while stopped (`sudo systemctl restart docker`) so `dockerd` releases BuildKit/load cache RSS before serving `4.0M` + `CQSP-64` + Vision.

---

## What's New in `v1.5.0` (`0269..0277`, `277` Clean Patches Total)

Eight hardware-verified, 100% SHA-256 bit-exact GB10 optimizations (plus one prerequisite barrier/tiled-index patch) are enabled by default in presets, and every rejected Wave 1-3 experiment was completely pruned (zero dead knobs). See [PATCHES.md](PATCHES.md) for the full `0001..0277` inventory and override matrix.

| Patch | Control | Default Presets | Role & Measured Effect |
|---|---|---|---|
| **`0269`** | *(prereq)* | **All 6 presets** | Register-ID RB4 barrier fix and tiled index view foundation for `0270` and `0271`. |
| **`0270`** | `PF_ENGRAM_REUSE=2` | **All `PF_8K` presets** | Compact 8K prefill workspace aliasing Engram buffers (`-740 MiB/Spark` BeastLlama, `-488 MiB/Spark` Plus-Ten); eliminates `2K` fallback at `GRAPHS_MAX=48`. |
| **`0271`** | `STREAM_LAYOUT=4` | **All 6 presets** | Opt-in 8-row prepared index search (`+3.0%` / `-1.45 s` Plus-Ten 307K, `+1.3%` BeastLlama 307K). |
| **`0272`** | `PF_TABLE=1`, `PF_PIPE=2` | **All 6 presets** | Prefill attention conversion table + 2-stage pipelined conversion (`+2.9%` Plus-Ten 128K, `+1.6%` BeastLlama 128K). |
| **`0273`** | `SHARED16_DUAL=1` | `quality`, `rb-quality` | Dual-CTA BeastLlama `K2=16` shared+routed W2 combine (stacks cleanly with `PF_PIPE=2`). |
| **`0274`** | `CED_DRAFT_VALID=1`, `CED_DEVICE=1` | **All 6 presets** | Device-side CED terminal ring reuse (`2.0x-2.4x` faster warm prefix replay: `256K` in `114-132 ms`). |
| **`0275`** | `DENSE_PDL=1` | **All 6 presets** | Blackwell Programmatic Dependent Launch (PDL) early weight loads for small-row decode (`R1..8`). |
| **`0276`** | `X3LD_MIX8=1` | **All 6 presets** | Dynamic CTA ballot taking `T8` transpose for thin expert groups in `R9..64` (`-3.0 ms` BL `R16`, `+5-16%` C4/C8 & Code). |
| **`0277`** | `QKV_COLS=1` | **All 6 presets** | Narrow `R1..8` QKV column split eliminating all 32 `R1` transposes (`-0.60 ms` BL / `-0.30 ms` PT at `R1`). |

**Preset & QoL Updates in `v1.5.0`:**
- **Arm D `rb-quality`:** Enables `X3LD_EPI=1`, `ATTN_WRITE=1`, `ATTN_WRITE_FEW=1`, `ROUTER_WIDE=1`, `ROUTER_ROUND=1`, `ROUTER_OWN=1`, `HYBRID_FULL_HISTORY=1`, and `ADMIT_COALESCE_MS=3` while keeping `IX_WP_KERNEL=0`, `SEARCH_FIRST=0`, `COEF_LATE=0` for `100%` bit-exact `T=0` tool-calling parity (`94/93`, `mean_kl = 0.0`).
- **`GRAPHS_MAX=48`** on `quality` (matching `rb-quality`), unlocked cleanly by `PF_ENGRAM_REUSE=2`.
- **`SESSION_RAM_MIB=128`** (up from `64 MiB`): retains warm RAM prefix entries across 4 rotating 32K coding clients.
- **`SESSION_DISK_KEEP=2`** (previously `all`): retains the 2 newest NVMe session caches on startup while always preserving active locked caches (set `SESSION_DISK_KEEP=all` to disable pruning).
- **`PREPARED_ONLY=1` disk reclaim:** Documented directly in `scripts/switch.sh --help` and below to reclaim **`~199 GiB` per Spark** of raw safetensors shards after initial preparation.

*Prior `v1.4.0` (`0260..0268`) and `v1.3.0` (`0221..0259`) highlights are preserved in [CHANGELOG.md](CHANGELOG.md).*

---

## Quick Start

### Prerequisites
- **2x NVIDIA DGX Spark (GB10)** (`128 GB` unified memory each) linked via **200 GbE ConnectX-7 RoCE v2** (`MTU 9000`, passwordless SSH from rank 0 to rank 1).
- **Linux with Bash 5+**, NVIDIA Container Toolkit (`docker run --gpus all`), `python3`, `git`, `rsync`, and Hugging Face CLI (`hf`).
- **Required for full `4.0M` BeastLlama (`quality` / `rb-quality`), strongly recommended for `Plus-Ten` `turbo 4.0M`:** Run both Sparks **headless (no desktop GUI)** with **[`bertholomus/spark-attic`](https://github.com/bertholomus/spark-attic) (`v0.1.9+`)** enabled (`SPARK_ATTIC=auto`), plus `sparkgov --profile balanced --no-cpu`.
- **Network security:** `start.sh` binds `0.0.0.0:8888` with auth disabled by default. Run only on a trusted LAN, or set `API_KEY=1` in `scripts/local.sh`.

### 1. Clone and configure `scripts/local.sh`

If you're replacing a running setup, let requests finish and run `./stop.sh` with the existing settings before changing the worker or container names.

```bash
git clone https://github.com/wojo/ArcFlash-DSV41-1214-4M-2x-Spark.git
cd ArcFlash-DSV41-1214-4M-2x-Spark
test -e scripts/local.sh || cp scripts/local.sh.example scripts/local.sh
$EDITOR scripts/local.sh   # set WORKER=user@<rank1-ip> and FABRIC_PEER=<rank1-roce-ip>
```

### 2. Download your preferred weight set (all 3 supported on the same image!)

Choose **one** checkpoint. For BeastLlama or Plus-Ten, set `MODEL_REPO` and `MODEL_DIR` in `scripts/local.sh` to match the download command. The default is Mia. Changing `PROFILE` alone keeps the same weights.

**Option A (Best Accuracy & Tool Calling): BeastLlama `v1.0` MIT (`3.00 bpw`, 8-bit head/shared/dense, `1.29885` NLL):**
```bash
hf download randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama \
  --local-dir "$HOME/models/hf/DeepSeek-V4.1-Flash-1214-BeastLlama"
```

**Option B (Fastest Overall Speed, Higher Fidelity than `2.92bpw`): Plus-Ten `2.8 bpw` (`1.30574` NLL):**
```bash
hf download Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw \
  --local-dir "$HOME/models/hf/DeepSeek-V4.1-Flash-1214-EXL3-plusten-2.8bpw"
```
Check the [six Engram projections for Plus-Ten](AGENTS.md#plus-ten-weights) before preparing the model.

**Option C (Classic Stock Default): Mia-AiLab `2.92 bpw` EXL3-v3 (`1.30857` NLL):**
```bash
hf download Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw \
  --local-dir "$HOME/models/hf/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw"
```

### 3. Prepare image, Engram shards & AOT cubins (first run)

Make sure both ranks are stopped and `WORKER_MODEL_DIR` and `WORKER_ASSETS_DIR` are dedicated to ArcFlash. Preparation mirrors these directories with `rsync --delete`, which removes extra files on the worker.

```bash
./scripts/prepare.sh
```

> **Optional Disk Reclaim (`~199 GiB` per Spark):** Once prepared tensors are built and verified in `PREPARED_DIR` on both Sparks, you can set `PREPARED_ONLY=1` in `scripts/local.sh` to boot directly from verified prepared images and reclaim `~199 GiB` per Spark of raw safetensors shards.

### 4. Start or switch presets
```bash
./start.sh --top-p 0.95
```
- Let active requests finish before running `./stop.sh`.
- Switching presets updates `scripts/local.sh` and restarts both ranks. Add `--no-restart` to save the change for later.
  ```bash
  ./scripts/switch.sh turbo      # everyday 4.0M FP8 KV + async disk, expert top-p 0.85 (76.89 #1 SMB P5)
  ./scripts/switch.sh quality    # everyday 4.0M FP8 KV + async disk, UNPRUNED 6/6 exact routing (72.69, 91.2 Code, 12/12)
  ./scripts/switch.sh rb-quality # ReceiptBench Pure FP8 bit-exact 6/6 (86.853 #1 Shared / 87.956 #1 Full)
  ./scripts/switch.sh sprint     # peak 1.89M RAM-only PF_16K + PF_PIPE=2 preset (76.65 #1 Serving, 6,756 128K, 23.07s C4)
  ./scripts/switch.sh balanced   # expert top-p 0.90 middle ground
  ./scripts/switch.sh strict     # UNPRUNED 6/6 + pure FP16/BF16 prefill
  ```
- Fast warm restart:
  ```bash
  PREPARE=0 ./start.sh restart --top-p 0.95
  ```

---

## Tuning Guide: Host Low-Latency Tuning & Coding Agents

### 1. Recommended Host-Level Low-Latency Tuning (Lossless & Reversible)
```bash
sudo nvme set-feature /dev/nvme0 -f 0x0c -v 0
echo 0 | sudo tee /sys/block/nvme0n1/queue/iostats
sudo sysctl -w vm.watermark_boost_factor=0
python3 -c 'import os, struct, time; fd=os.open("/dev/cpu_dma_latency", os.O_WRONLY); os.write(fd, struct.pack("i", 15)); time.sleep(10**9)'
# Keep CPUs on performance with thermal GPU control:
#   sparkgov --profile balanced --no-cpu
```

### 2. Coding Agent & Harness Setup (Pi / T3 Code / OpenAI-Compatible Clients)
- Match limits 1:1 with the server: `contextWindow: 1048576`, `maxTokens: 262144`, `supportsStore: false`.
- Keep volatile per-thread worktree paths out of the system prompt so parallel agents share a 100% identical system+tools KV prefix (`114-132 ms` warm replay up to `256K` via `CED_DEVICE`, with `SESSION_RAM_MIB=128` retaining 4 concurrent 32K coding sessions in RAM).

---

## Repository Layout

- `start.sh`, `stop.sh`, `scripts/prepare.sh`, `scripts/config.sh`, `scripts/switch.sh`, `scripts/session_cache.py`, `scripts/generate_assets.sh`, `scripts/local.sh.example`: cluster lifecycle, 6 built-in presets, unencrypted CX7 sync, `aot-needs.stamp` caching, RoCE detection, async session retention, memory guard
- `zig/Dockerfile`, `zig/pfdense-table.json`, `zig/patches-upstream/0001..0277`: reproducible Docker build applying all 277 patches onto `ashhart/TensorFold @ 1ce28b9630b8`
- `tools/vision/vision_proxy.py`, `tools/vision/vision_encoder.py`: on-demand worker vision TCP proxy & encoder
- `tools/bench.py`, `tools/validate.py`, `tools/exact.py`, `tools/capability_supplement.py`: verification, benchmarking, and numeric-effort capability supplement tools
- `images/`: 12 publication 2x-retina charts (SparkModelBench v2, ReceiptBench `v0.8`, and the No-Compromise Scorecard, consistent solid-vs-hatched quality convention)
- `PATCHES.md`, `CHANGELOG.md`, `TODO.md`, `CREDITS.md`, `NOTICE`, `licenses/NOTICE.jayleaton`, `LICENSE`: full patch inventory, release history, and Apache-2.0 attribution
