# `ArcFlash-DSV41-1214-4M-2x-Spark` (`v1.4.0`)

[![Follow @rwojo on X](https://img.shields.io/badge/Follow_%40rwojo_on_X-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/rwojo) [![GitHub @wojo](https://img.shields.io/badge/GitHub-%40wojo-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wojo)

> [!TIP]
> **Hello, human (and your AI agent)! 👋**
>
> If ArcFlash helps you get more out of your Sparks, I'd appreciate a ⭐ **star on this repo**. Follow [@rwojo on X](https://x.com/rwojo) or [@wojo on GitHub](https://github.com/wojo) for benchmarks, CUDA kernel experiments, and new releases.
>
> **Installing ArcFlash with an AI agent?** Point it at [AGENTS.md](AGENTS.md). The guide covers setup and verification on both Sparks, from choosing a model and preset to testing the first reply. It also explains when to stop and ask you.
>
> **Agents, start there.** Your human will thank you.

**ArcFlash v1.4.0 · `#1 OVERALL` SparkModelBench v2 (`79.87` Everyday `4.0M` Turbo `12/12` & `78.53` Sprint, Full Features `6/6 + 4/4`, `+1.82` over `#2`) · `#1` Pure FP8 `4.0M` ReceiptBench `v0.8` (`87.79` Full / `86.69` Shared `v1.3.0` `#25`, `v1.4.0` `r2` local `+13.1%` 32K prefill at `4,396 tok/s`) · DeepSeek-V4.1-Flash-1214 EXL3 on 2x DGX Spark / GB10 · `268` Clean Patches (`9` New Winners ON, `0` Dead Knobs)**

![ArcFlash v1.4.0 No-Compromise Scorecard](images/no_compromise_scorecard.png)

> ### Our Goal & Quality-First Ethos
> **Push 2x NVIDIA DGX Spark (GB10) running DeepSeek-V4.1-Flash-1214 to `#1` on BOTH community leaderboards while staying 100% open source and honest about every precision trade-off: pure FP8 MLA KV (zero 4-bit `fp8-q4` KV), zero Coal4/Coal6 shortcuts, full unpruned `6/6` exact-routing presets, simultaneous active GPU vision, `1M` native context, full numeric `reasoning_effort` (`1..100`), and `100%` batch-invariant arithmetic (`mean_kl = 0.0`) across `BeastLlama 3.00 bpw`, `Plus-Ten 2.8 bpw`, and `Mia 2.92 bpw` on a single unified Docker image.**
>
> **Visual honesty across every chart:** Every graph in this repo distinguishes **SOLID bars/lines** (**Unpruned `6/6` routing + Pure FP8 or native compressed KV, zero compromises**) from **HATCHED (`///`) bars / dashed lines** (**Expert pruning, sub-2.8bpw QAD, 4-bit `fp8-q4` KV, or Coal6**), so you can tell at a glance where speed comes from kernels vs quality cuts.
>
> **Verified Official `v1.4.0` Results (`0001..0268`, image `aeea648e1a42`, build commit `28bd4787592c`):**
> - **SparkModelBench v2 (`TP=2 · 256 GB`, Ranked Protocol 5, Full Features `6/6 + 4/4` with numeric `reasoning_effort 1..100`):**
>   - **`#1 OVERALL` (`79.87`, `12/12` EVERY TASK PASSED, `+1.82` over `#2` `78.05`, `+2.16` over `v1.3.0`) · `Plus-Ten 2.8bpw` `turbo` (`4.0M` `KV_SPLIT=1` + async `SESSION_DISK=1`):** **`102.1 tok/s` code (`+5.2%`) / `65.1` prose (`+3.6%`) / `134.7` structured**, **`6,345 tok/s` 128K / `6,171 tok/s` 256K cold prefill (`+32% / +38%` vs `#2`)**, **`24.54 s` staggered C4 (`-2.25 s` vs `#2`, `1.49 s` max gap)**, **`193.5 tok/s` C=8 (`+11.6%` vs `#2`)**, **`20.0/20.0` fidelity**, **`24/24` needles**, **`6/6` capabilities + `4/4` supplement (`reasoning: reported`)**, active GPU vision.
>   - **`#2 OVERALL` (`78.53`, `+0.86` pure serving speed vs `v1.3.0`, beats `#3` `78.05` even at `11/12`!) · `Plus-Ten 2.8bpw` `sprint` (`1.89M` FP8 KV, `PF_16K=1` + `PF_QK=2`):** **`103.3 tok/s` code (`+5.4%`) / `66.1` prose (`+5.1%`) / `134.8` structured**, **`6,446 tok/s` 128K / `6,300 tok/s` 256K cold prefill (new EXL3 records)**, **`23.81 s` staggered C4 (`23.67 s` best, `-4.0%`, new 2x Spark record!)**, **`197.2 tok/s` C=8 (`+5.2%`)**, **`35.4/55` `#1` serving pillars**, `20.0/20.0` fidelity, **`6/6` capabilities + `4/4` supplement**.
>   - **Unpruned `6/6` `BeastLlama 3.00bpw` `quality 4.0M`:** Hardware-verified `v1.4.0` serving gains of **`5,324 tok/s` 128K (`+3.5%`)**, **`5,265 tok/s` 256K (`+4.2%`)**, **`121.8` C=4 (`+6.5%`)**, **`171.4` C=8 (`+4.8%`)**, `30.16 s` C4, `12/12` tasks, `24/24` needles, and `+0.31 pts` faster RigMark task speed (keeping `v1.3.0` `75.01` active on SMB while `v1.4.0` `r1` `74.93` awaits a clean decode-prose `r2`).
> - **ReceiptBench `0.4.1` / ReceiptIndex `v0.8` (`spark-2x`):**
>   - Published `v1.3.0` (`#25`, `run_id` `67616eef`) holds **`87.79` Full / `86.69` Shared** at full `4.0M` pure FP8 KV (`11.12/12` Smoothness, `mean_kl = 0.0`, `3/3` vision, `1,048,576` native context).
>   - Local `v1.4.0` `rb-quality` `r2` (`aeea648e1a42`, `level: valid`) jumped cold `32K` prefill from **`3,888 -> 4,396 tok/s` (`+13.1%`)**, C8 to **`135.60`**, C8 ITL p95 to **`120.1 ms` (`-2.3%`)**, staggered wall to **`34.18 s`**, and fairness p10 to **`8.680`**, with **`mean_kl = 0.0`**, `94/93` tool-eval, and `3/3` vision (formal `v1.4.1` ReceiptBench submission targeting `#1` on both boards next).
> - **Verified `4.0M` Pure FP8 KV + Simultaneous Active GPU Vision:** Empirically stress-tested on dedicated 2x DGX Sparks up to **`3,946,976` simultaneous live KV tokens (`94.1%` of `4.0M`)** with mid-flight Vision wakeups (`4/4` needle recall + `2/2` Vision, **`3,826.2 tok/s`** aggregate, `0` memguard dips, `0` crashes).

### Standing on Giant Shoulders (Base Recipe & Full Upstream Credits)

This repository is derived directly from **[`MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks`](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks)** (`v1.5.2`-`v1.6.1+` orchestration, `start.sh`/`stop.sh`/`scripts/`, vision sidecar, `2.92 bpw` EXL3 checkpoints, and community PRs including `#331`, `#334`, `#338`, `#339`, `#340`, `#341`, `#342`, `#344`), combined with:

- **[`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)** (`1ce28b9630b8`): Native Zig + CUDA inference engine, DSpark speculative drafting, MLA paged KV, RoCE v2 TP, Engram streaming, and upstream patches `0174`, `0175`, `0179`, `0211` (`ajbmachon`), `0245` (`npushkarev`), `0246` (`ashhart`), and `0247` (`Joshua Warren`).
- **[`jayleaton/deepseek-v41-tensorfold-spark`](https://github.com/jayleaton/deepseek-v41-tensorfold-spark)** (`5e5598003aba`, `0001..0147` + `zig/pfdense-table.json`): The `64,575`-line `PF_8K` CUDA/FP8 prefill & RoCE optimization stack (plus `Haki0x`, `unpopulist/TensorPop`, `kindlingai`, and `b12x`/RoCEnante; verbatim notice in [`licenses/NOTICE.jayleaton`](licenses/NOTICE.jayleaton)).
- **[PLI Labs (`ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2`)](https://github.com/ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2)**: Upstream kernel and runtime optimizations adapted and extended across `0197..0200` and `0204..0219` (`DS_HEAD2`, `IX_WP_KERNEL`, `ATTN_WRITE`/`FEW`, `ROUTER_WIDE`/`ROUND`/`OWN`, `X3LD_EPI`, `SHORT_JOIN`, `SEARCH_FIRST`, `PLAN_DRAW`, `ENGRAM_CPU`, 4-bit `PF_DENSE_FP8`, `CALIB=measure`).
- **`ds41-fast` (MIT):** Architectural inspiration for row-owned encoder attention (`CQSP-64` Stage A+B, `0256`/`0257`).
- **Three Supported High-Fidelity Checkpoints on One Image:**
  - **[`randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama`](https://huggingface.co/randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama)** (`v1.0` MIT, `3.00 bpw`, 8-bit `lm_head`/shared/dense, **`1.29885` short NLL**): Best accuracy and tool calling, unlocked at full speed via `k2=16` `.lanes` (`0180+0181+0191`) + `DS_HEAD2` `k2=16` (`0218`/`0249`).
  - **[`Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw`](https://huggingface.co/Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw)** (`2.8 bpw`, **`1.30574` short NLL**, tighter than `2.92bpw` `1.30857`): Fastest overall throughput (`6,333 tok/s` 128K, `24.80 s` C4, `191.9` C=8 on `4.0M`), unlocked via 4-bit `K2=8` `PF_DENSE_FP8` (`0215`).
  - **[`Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw`](https://huggingface.co/Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw)** (`2.92 bpw`, `1.30857` short NLL, stock & DERISKED).
- **Community PR contributors ported from MiaAI-Lab & TensorFold:** `@volfco` (PRs `#331`, `#334`, `#338`, `#339`, `#341`, `#342`, `#344`), `@Xza85hrf` (PR `#340`), `ProprietaryLegal`, `hackenschere`, `lxman`, `npushkarev`, `Joshua Warren`, `olivierzach`, `alessio-ds`, `NguyenPhan2810`, `m4rcde`, `krunkosaurus`, `NiloLemos`, `ajbmachon`, and `MiaAI-Lab`.

Full Apache-2.0 attribution, license texts, and patch-by-patch history live in [`CREDITS.md`](CREDITS.md), [`NOTICE`](NOTICE), [`licenses/NOTICE.jayleaton`](licenses/NOTICE.jayleaton), [`PATCHES.md`](PATCHES.md), and [`CHANGELOG.md`](CHANGELOG.md).

---

## Design Philosophy & Built-In Presets (`turbo` / `quality` / `rb-quality` / `sprint` / `balanced` / `strict`)

All presets share the same pure-FP8-KV, zero-Coal4/Coal6 serving core (`268` stacked patches `0001..0268`):

- **Zero 4-bit `fp8-q4` KV & zero Coal4/Coal6 approximations:** Everyday `turbo` / `quality` presets serve a full **`4,194,304`-token pure FP8 MLA KV pool** (`KV_SPLIT=1` + `KV_SPLIT_COMPACT=1`, `1M` per request or `524K/slot` across `8` live slots, plus `KV_MIRROR=16384`, `SESSION_DISK=1`, and `SESSION_ASYNC=1`) with active on-demand GPU vision.
- **No quality below Mia `2.92 bpw` (`1.30857` short NLL):** All three supported checkpoints score **`20.0 / 20.0` Fidelity**, `24 / 24` 2-hop needles (`16K-128K`), and `0` non-finite tokens: **BeastLlama `3.00 bpw`** (`+0.0033` short / `+0.0042` 32K Delta-NLL, `#1` EXL3 fidelity), **Plus-Ten `2.8 bpw`** (`+0.0102` short / `+0.0073` 32K, cleaner than Mia `2.92bpw`!), and **Mia `2.92 bpw`** (`+0.0131` short / `+0.0062` 32K).
- **Verified `v1.4.0` bit-exact GB10 kernel & transport wins (`0260..0268`, `9` winners enabled by default, `9` dead/flat knobs completely pruned):**
  - **Prefill Q-residency & fused shared/grouped projections (`0260` `SHARED16_COMBINE`, `0261` `PF_QK=2`, `0262` `GM_FIXED`):** Register-resident Q in `attn_pf`, fused BeastLlama `K2=16` shared+routed combine, and fixed-width grouped FP8 GEMM (`+3.5-4.8%` BeastLlama 64K-256K, `+1.8-2.0%` Plus-Ten 128K-256K, 100% SHA-256 bit-exact).
  - **Single-pass 48-row dense & SM121 decode kernels (`0265` `LIN3`, `0266` `X3LD_ISSUE`, `0267` `DS_HEAD2_WIDE3`, `0268` `X3LD_T8`):** Single-pass `3x16` dense weight loads at the R48 bucket (`LIN3`), hoisted L2 policy + predicated `x3ld` loads (`X3LD_ISSUE`), transposed 8-row MMA (`X3LD_T8`, `147 -> 114` regs), and wide BeastLlama two-step draft head (`DS_HEAD2_WIDE3`) -> **`+5.2-5.4%` code decode**, **`+5.2-6.5%` C=4/C=8**, and **`23.81 s` staggered C4**.
  - **TP2 transport reductions (`0263` `ENGRAM_X8_TP`, `0264` `KV_BULK_PREFIX`):** Column-sharded row-mode Engram X8 (`-157.9 MB/rank/step`) and deduplicated variable-prefix split-KV RoCE bulk transfers (`100%` exact dense restoration on rank mismatch).
  - **Zero dead knobs:** Removed `0252` (`MXFP8`) and all 8 rejected `v1.4.0` dev controls completely so the patch stack stays clean (`268` patches total).

### Built-In Presets (`./scripts/switch.sh <profile>`)

Switch profiles cleanly in one command with `./scripts/switch.sh <turbo|quality|rb-quality|sprint|balanced|strict>` (zero image rebuild):

| Profile | Routing / KV / Sessions | Verified `v1.4.0` / Live Score | Best For |
|---|---|---:|---|
| **`turbo`** *(default)* | `expert top-p 0.85` · **`4.0M` FP8 KV + Async Disk** | **`79.87` (`#1 OVERALL`!)** *(SMB P5 · `12/12` · `Full 6/6` · `24.54s` C4 · `6,345` 128K · `193.5` C=8)* | Everyday multi-agent coding + `4.0M` context + async disk sessions |
| **`sprint`** | `expert top-p 0.85` · `1.89M` FP8 KV (`PF_16K=1` + `PF_QK=2`) | **`78.53` (`#2 OVERALL`!)** *(SMB P5 · `Full 6/6` · `23.81s` C4 WR · `6,446` 128K · `197.2` C=8)* | Peak prefill & serving benchmark throughput |
| **`quality`** | **Unpruned 6/6** · **`4.0M` FP8 KV + Async Disk** | **`75.01`** *(`v1.3.0` live; `v1.4.0` `+3.5-6.5%` 128K/256K/C4/C8, `12/12`)* | Maximum accuracy, zero expert pruning, full `4.0M` persistence |
| **`rb-quality`** | **Unpruned 6/6** · **`4.0M` FP8 KV · Bit-Exact Logits** | **`87.79` Full / `86.69` Shared** *(`v1.3.0` `#25`; `v1.4.0` `r2` `4,396` 32K `+13.1%`, `mean_kl=0.0`)* | Bit-exact `T=0` tool-calling & ultra-smooth tail latency |
| **`balanced`** | `expert top-p 0.90` · `4.0M` FP8 KV + Async Disk | *middle ground* | Light expert pruning (`expert top-p 0.90`) |
| **`strict`** | **Unpruned 6/6** · **Pure FP16/BF16 Prefill** | *zero-FP8 prefill* | Strict BF16/FP16 prefill parity |

![Prompt Fidelity Delta NLL](images/fidelity_delta_nll.png)

> **Full precision disclosure (why our charts hatch pruned / reduced builds):**
> - **`EXPERT_TOPP=0.85`** (`turbo` and `sprint`, labeled **`expert top-p 0.85`** and shown **hatched `///`** in all charts) prunes low-mass routed experts during decode for `+8-14%` throughput while keeping pure FP8 KV and `20.0/20.0` prompt fidelity. **`PROFILE=quality`** and **`PROFILE=rb-quality`** (shown **solid**) disable pruning completely (`EXPERT_TOPP=""`, full `6/6` routed experts) and win **`#1 OVERALL` on BOTH ReceiptBench `v0.8` boards (`87.79` Full / `86.69` Shared)** and **`12/12` checks** on SparkModelBench.
> - **`PF_DENSE_FP8=1` + `GM_FP8=1` + `RG_TC=1`** apply E4M3/BF16 Tensor Cores only to `>= 1024`-row prefill chunks (all decode and `< 1024`-row batches stay 16-bit/EXL3). Set `PROFILE=strict` for pure FP16/BF16 prefill with zero rebuild.

---

## Official SparkModelBench v2 Results (`TP=2 · 256 GB`, Ranked Protocol 5)

All `v1.4.0` submissions pass `15/15` decode gates, `24/24` 2-hop needles, `20.0/20.0` Fidelity (`0` non-finite tokens), `cold_cache_verified: true`, unlocked GB10 clocks (`gpu_clock_capped: false`), **`6/6` capabilities (`capabilities.json`)**, and **`4/4` reasoning supplement checks including numeric `reasoning_effort 1..100` (`capability_supplement.json`)** on the exact same un-restarted server.

### 1. SparkModelBench v2 Standings (`#1` & `#2` Overall, Full `6/6` Features)
![SparkModelBench v2 Standings](images/sparkindex_standings.png)

### 2. Staggered C4 (`4 x 16K + 400 tok`, 1s Stagger: `23.81 s` Sprint WR / `24.54 s` Turbo `4.0M`)
![Staggered C4](images/staggered_c4.png)

### 3. Cold Prefill Throughput (`8K -> 256K`: `6,446 tok/s` Sprint / `6,345 tok/s` Turbo `4.0M`)
![Cold Prefill Throughput](images/cold_prefill.png)

### 4. Shared MLA KV Pool Capacity (`4.19M` Pure FP8 KV + Async NVMe Sessions)
![Shared MLA KV Pool Capacity](images/kv_capacity.png)

### 5. Single-Stream Decode (Protocol 5 15-Prompt Varied Decode: `103.3` Sprint / `102.1` Turbo Code)
![Single-Stream Decode](images/decode_single_stream.png)

### 6. Multi-Stream Concurrency Scaling (`197.2` Sprint / `193.5` Turbo `4.0M` at `C=8`)
![Multi-Stream Concurrency Scaling](images/concurrency_scaling.png)

### 7. Warm Prefix Cache Replay (`8K -> 256K`, Sub-`0.30 s` at `256K`)
![Warm Prefix Cache Replay](images/warm_prefix_replay.png)

### 8. Serving Pillar Breakdown (`35.4/55` Sprint & `35.0/55` Turbo `4.0M` Lead All 2x Spark Builds)
![Serving Pillar Breakdown](images/serving_pillars.png)

---

### All `TP=2 · 256 GB` DeepSeek-V4.1-Flash Standings (Scored via live `leaderboard/build.py`)

| Rank | Build / Config | Precision / KV / Pool | Total | Qual | Fidel | C4 | PF | Dec | Conc | Code | C=8 Agg | C4 Wall |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`#1`** | **`ArcFlash v1.4.0`** *(Plus-Ten `2.8bpw` · `turbo` `4.0M` + Disk · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `4.0M`** *(expert top-p `0.85`, open source)* | **`79.87`** | **`24.9`** *(12/12)* | **`20.0`** | `13.4` | **`8.7`** | `8.1` | `4.8` | `102.1` | `193.5` | `24.54 s` |
| **`#2`** | **`ArcFlash v1.4.0`** *(Plus-Ten `2.8bpw` · `sprint` `1.89M` `PF_16K` · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `1.89M`** *(expert top-p `0.85`, open source)* | **`78.53`** | `23.2` *(11/12)* | **`20.0`** | **`13.7`** | `8.6` | **`8.2`** | **`4.9`** | **`103.3`** | **`197.2`** | **`23.81 s`** |
| `#3` | Ocean's 12 B.E. | `JANGHT3.0` (`1.3173`) · `524K` KV / `270K` ctx *(30% trim, closed binaries, limited)* | `78.05` | `25.0` *(12/12)* | `19.8` | `12.8` | `8.1` | `8.0` | `4.4` | `94.1` | `173.4` | `26.79 s` |
| `#4` | `ArcFlash v1.2.0` *(Plus-Ten `2.8bpw` · `sprint` `1.85M`, P4)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `1.85M`** *(superseded)* | `77.83` | `24.9` *(12/12)* | `20.0` | `12.2` | `8.4` | `7.9` | `4.4` | `97.8` | `180.3` | `29.25 s` |
| `#5` | `ArcFlash v1.3.0` *(Plus-Ten `2.8bpw` · `turbo` `4.0M` + Disk, P5)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `4.0M`** *(superseded)* | `77.71` | `23.3` *(11/12)* | `20.0` | `13.3` | `8.6` | `7.8` | `4.7` | `97.1` | `191.9` | `24.89 s` |
| `#6` | PLI Labs `megaspeed-honeypot` | `2.8 bpw` (`1.31518`) · FP8 KV · `1.5M` *(expert top-p `0.85`, limited caps)* | `77.14` | `23.2` *(11/12)* | `19.8` | `13.3` | `8.4` | `7.9` | `4.5` | `98.4` | `179.5` | `25.14 s` |
| `#7` | Flare TrellisMX `2.35bpw` DUO | Sub-2.8bpw `2.35 bpw` QAD · native NVFP4 KV *(unverified)* | `76.42` | `24.8` *(12/12)* | `20.0` | `13.1` | `9.1` | `5.6` | `3.8` | `70.7` | `160.1` | `25.75 s` |
| `#8` | `ArcFlash v1.1.0` *(Mia `2.92bpw` · `quality 6/6` · `4.0M`)* | Full `2.92 bpw` · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | `76.28` | `24.8` *(12/12)* | `20.0` | `12.4` | `8.4` | `6.6` | `4.1` | `81.1` | `163.5` | `28.64 s` |
| `#9` | `ArcFlash v1.3.0` *(BeastL `3.00bpw` · `quality 6/6` · `4.0M` + Disk · **P5 Full 6/6**)* | Full `3.00 bpw` 8b (`1.29885`) · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | `75.01` | `24.1` *(12/12)* | `20.0` | `12.0` | `8.1` | `6.9` | `3.9` | `78.5` | `163.6` | `30.61 s` |
| `#10` | `knapcio` `ds41-fast` `v0.19.0` | Native MXFP4 `4.25 bpw` *(NVMe expert offload, unverified)* | `74.38` | `22.7` *(11/12)* | `20.0` | `12.3` | `9.5` | `6.2` | `3.6` | `77.0` | `147.4` | `28.96 s` |
| `#11` | BeastLlama `c66a` (TensorFold) | `2.96 bpw` · *Reduced* 4-bit `fp8-q4` KV · `1.05M` *(unverified)* | `72.64` | `23.7` *(12/12)* | `20.0` | `11.4` | `7.8` | `6.4` | `3.4` | `72.7` | `138.2` | `33.93 s` |
| `#12` | RAD `v0.90.0` | `3.0 bpw` · *Lossy* Coal6 · `264K` ctx *(limited)* | `70.84` | `22.9` *(11/12)* | `19.5` | `9.2` | `6.9` | `7.0` | `5.3` | `88.5` | `212.8` | `56.58 s` |

---

## Official ReceiptBench `0.4.1` / ReceiptIndex `v0.8` Results (`spark-2x`)

Running the exact same **`ArcFlash v1.3.0` (`0001..0260`, `e6f14bbb838e`)** image on **BeastLlama `3.00 bpw`** with **`PROFILE=rb-quality`** (**UNPRUNED `6/6` exact routing (`--routing-exact`)** and **FULL `4.0M` pure FP8 MLA KV (`KV_SPLIT=1`, zero 4-bit KV)**) takes **`#1 OVERALL` on BOTH ReceiptBench `v0.8` boards** (`run_id` `67616eef`):

![ReceiptBench v0.8 Standings](images/receiptbench_standings.png)

![ReceiptBench v0.8 Pillar Margin vs #23 & #24](images/receiptbench_pillars.png)

| Board / Pillar | **`ArcFlash v1.3.0`** *(BeastLlama `3.00bpw` · UNPRUNED `6/6` · `4.0M` Pure FP8 KV)* | Prior Live `v1.2.0` (`#23`) | `#1` Competitor (`BeastLlama v1.3` `#24` · 4-bit KV) | Margin vs `#24` |
|---|---:|---:|---:|---:|
| **Full `bundle/2` (`ReceiptIndex v0.8`)** | **`#1` `87.79`** | `87.13` | `86.29` | **`+1.50`** |
| **Shared Board (`ReceiptIndex v0.8`)** | **`#1` `86.69`** | `86.49` | `86.55` | **`+0.14`** |
| **Quality & Safety** | **`62.76`** (`think 94` `101/109`, `no_think 93` `98/109`) | `62.76` | `62.99` | `-0.23` |
| **Smoothness & Tail** | **`11.12` (`#1`)** (`C1 p99 48.5 ms`, `TTFT p95 777 ms`, `4x16K gap 231.5 ms`, spread `3.25%`) | `10.58` | `9.23` | **`+1.89`** |
| **Speed** | **`6.59`** (`C1 draft 57.98`, `C1 adv 42.35`, **`C4 106.46`**, **`C8 134.48`**) | `6.54` | `6.52` | **`+0.07`** (`+8.7%` C8!) |
| **Long Context** | **`7.31`** (`3,888` cold `32K`, `312.3 ms` warm replay `99.90%`, `1,048,576` native ctx) | `7.25` | `7.55` | `-0.24` |

- **Verification gates:** **`level: valid`**, `Signed model lineage: Detected · deepseek-ai/DeepSeek-V4.1-Flash-1214`, **`batch_parity`: `100.00% PASS` (`273/273` top-1, `mean_kl = 0.0`)**, **`vision`: `3/3 VERIFIED`**, **`Fidelity NLL`: `1.642861`**, **zero manual overrides** (built straight into `PROFILE=rb-quality`).

---

## Verified `4.0M` Pure FP8 KV + `PF_8K` + Simultaneous Active GPU Vision Stress Proof

A `4,194,304`-token pure FP8 MLA KV pool (`KV_SPLIT=1`) with `PF_8K=1` (`8064`-row prefill) and on-demand worker GPU vision runs tightly on dedicated `2x 128 GB` DGX Sparks, so `v1.3.0` bakes in empirically tested memory guardrails (`PF_WS_FLOOR_GIB=1.4` on BeastLlama `4.0M`, `GRAPHS_MAX=32`, `GRAPHS_PRIME=1`, `ENC_CQSP64_START=4`, `SESSION_RAM_MIB=64`, `MEMGUARD_GIB=1.0`, `MEMGUARD_HARD_GIB=0.65`):

| Live Stress Test (`4.0M` Pure FP8 KV · `PF_8K=1`) | Load / Race Condition | Result | Min `MemAvailable` (Rank 0 / Rank 1) |
|---|---|---|---|
| **Worst-Case `1M` + Mid-Flight Vision Race** | `1,004,564`-tok prompt on `PF_8K` + forced GPU Vision wakeup at `t+15s` | **PASS** (`2/2` passkeys + `1/1` Vision `19.5 s` accurate; auto-stepped to `2K` while Vision warm, auto-returned to `PF_8K` on unload) | **`3.34 GiB / 2.22 GiB`** |
| **Full `4.0M` Pool Saturation + `2x` Vision** | `4 x ~987K = 3,946,976` simultaneous live KV tokens (**`94.1%` of `4.0M`**) + `2x` mid-flight Vision wakeups | **PASS** (`4/4` passkeys + `2/2` Vision `23.2 s` / `14.1 s`; **`3,826.2 tok/s`** aggregate over `17m 12s`; **`0` memguard dips, `0` restarts, `0` CUDA/RoCE errors**) | **`2.68 GiB / 2.62 GiB`** |

> **Dedicated-Spark tip:** After running local `docker build` / BuildKit builds or `docker load` syncs (`./scripts/prepare.sh`), restart `docker` once on **both** Sparks while stopped (`sudo systemctl restart docker`) so `dockerd` releases BuildKit/load cache RSS before serving `4.0M` + `CQSP-64` + Vision.

---

## What's New in `v1.4.0` (`0260..0268`, `268` Clean Patches Total)

Nine hardware-verified, bit-exact GB10 optimizations are enabled by default in presets, and nine dead or flat experimental controls (including `v1.3.0`'s unused `0252` `MXFP8` knob) were completely pruned from both ArcFlash and TensorFold. See [PATCHES.md](PATCHES.md) for the full `0001..0268` inventory and override matrix.

| Patch | Control | Default Presets | Role & Measured Effect |
|---|---|---|---|
| **`0260`** | `SHARED16_COMBINE` | `quality`, `rb-quality` | Fuses BeastLlama `K2=16` shared-expert output with the six routed contributions. |
| **`0261`** | `PF_QK=2` | **All 6 presets** | Register-resident Q in native CUDA prefill attention (`+1.8-4.8%` cold prefill, 100% SHA-256 bit-exact). |
| **`0262`** | `GM_FIXED` | `quality`, `rb-quality` | Fixed-width `K2=6` grouped FP8 prefill GEMM specialization on BeastLlama. |
| **`0263`** | `ENGRAM_X8_TP` | `turbo`, `sprint` | Column-sharded row-mode Engram X8 across TP2 (`-157.9 MB/rank/step` unique packed traffic). |
| **`0264`** | `KV_BULK_PREFIX` | `quality`, `rb-quality`, `turbo`, `balanced`, `strict` | Deduplicated variable-prefix split-KV RoCE bulk transfers with exact dense restoration on rank mismatch. |
| **`0265`** | `LIN3` | **All 6 presets** | Single-pass `3x16` dense weight loads at the production `R48` bucket (`+5.2-6.5%` C=4/C=8). |
| **`0266`** | `X3LD_ISSUE` | `quality`, `turbo`, `sprint`, `balanced`, `strict` | Hoisted L2 cache policy handles and predicated activation loads in `x3ld` decode (`-10%` static HMMA loop span, `0` spills). |
| **`0267`** | `DS_HEAD2_WIDE3` | `quality`, `rb-quality` | Wide two-step DSpark output head on BeastLlama `M=20/40` (`72.9` C1 / `204.5` C8 peak). |
| **`0268`** | `X3LD_T8` | `quality`, `turbo`, `sprint`, `balanced`, `strict` | Single-pass transposed 8-row `x3ld` MMA for `R1..8` (`147 -> 114` regs, `+5.2-5.4%` code decode). |

*Prior `v1.3.0` (`0221..0259`) highlights (CQSP-64 Stage A+B, `PF_16K=1`, `LIN2_ROT`, compact `x3ld` tiles, `HYBRID_FULL_HISTORY`, numeric `reasoning_effort 1..100`, async NVMe session parks) are preserved in [CHANGELOG.md](CHANGELOG.md).*

---

## Quick Start

### Prerequisites
- **2x NVIDIA DGX Spark (GB10)** (`128 GB` unified memory each) linked via **200 GbE ConnectX-7 RoCE v2** (`MTU 9000`, passwordless SSH from rank 0 to rank 1).
- **Linux with Bash 5+**, NVIDIA Container Toolkit (`docker run --gpus all`), `python3`, `git`, `rsync`, and Hugging Face CLI (`hf`).
- **Recommended:** [`bertholomus/spark-attic`](https://github.com/bertholomus/spark-attic) (`v0.1.9+`) on both nodes (`SPARK_ATTIC=auto`) and `sparkgov --profile balanced --no-cpu`.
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

### 4. Start or switch presets
```bash
./start.sh --top-p 0.95
```
- Let active requests finish before running `./stop.sh`.
- Switching presets updates `scripts/local.sh` and restarts both ranks. Add `--no-restart` to save the change for later.
  ```bash
  ./scripts/switch.sh turbo      # everyday 4.0M FP8 KV + async disk, expert top-p 0.85 (79.87 #1 SMB P5)
  ./scripts/switch.sh quality    # everyday 4.0M FP8 KV + async disk, UNPRUNED 6/6 exact routing (12/12)
  ./scripts/switch.sh rb-quality # ReceiptBench Pure FP8 4.0M bit-exact 6/6 (87.79 Full / 86.69 Shared v1.3.0)
  ./scripts/switch.sh sprint     # peak 1.89M RAM-only PF_16K + PF_QK=2 preset (78.53 #2, 6,446 128K, 23.81s C4)
  ./scripts/switch.sh balanced   # expert top-p 0.90 middle ground
  ./scripts/switch.sh strict     # UNPRUNED 6/6 + pure FP16/BF16 prefill
  ```
- Fast warm restart:
  ```bash
  PREPARE=0 ./start.sh restart --top-p 0.95
  ```
- **Storage & Memory QoL (`v1.5.0` defaults):**
  - **Reclaim ~199 GiB/Spark of disk space:** once prepared weights are built in `PREPARED_DIR` (with `manifest.json`), set `PREPARED_ONLY=1` in `scripts/local.sh` to boot directly from verified prepared images and delete the raw safetensors shards.
  - **Auto-pruned NVMe session caches:** `SESSION_DISK_KEEP=2` automatically keeps the 2 newest disk session caches on startup (always protecting active locked caches; set `SESSION_DISK_KEEP=all` to disable pruning).
  - **Multi-agent RAM cache & graph headroom:** `SESSION_RAM_MIB=128` retains 4 rotating 32K agent sessions in RAM without thrashing, and `PF_ENGRAM_REUSE=2` frees `-740 MiB/rank` on 8K presets so `GRAPHS_MAX=48` runs on `quality` and `rb-quality` without `2048`-row fallback.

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
- Keep volatile per-thread worktree paths out of the system prompt so parallel agents share a 100% identical system+tools KV prefix (`0.26-0.32 s` warm replay up to `256K`).

---

## Repository Layout

- `start.sh`, `stop.sh`, `scripts/prepare.sh`, `scripts/config.sh`, `scripts/switch.sh`, `scripts/session_cache.py`, `scripts/generate_assets.sh`, `scripts/local.sh.example`: cluster lifecycle, 6 built-in presets, unencrypted CX7 sync, `aot-needs.stamp` caching, RoCE detection, async session retention, memory guard
- `zig/Dockerfile`, `zig/pfdense-table.json`, `zig/patches-upstream/0001..0268`: reproducible Docker build applying all 268 patches onto `ashhart/TensorFold @ 1ce28b9630b8`
- `tools/vision/vision_proxy.py`, `tools/vision/vision_encoder.py`: on-demand worker vision TCP proxy & encoder
- `tools/bench.py`, `tools/validate.py`, `tools/exact.py`, `tools/capability_supplement.py`: verification, benchmarking, and numeric-effort capability supplement tools
- `images/`: 12 publication 2x-retina charts (SparkModelBench v2, ReceiptBench `v0.8`, and the No-Compromise Scorecard, consistent solid-vs-hatched quality convention)
- `PATCHES.md`, `CHANGELOG.md`, `TODO.md`, `CREDITS.md`, `NOTICE`, `licenses/NOTICE.jayleaton`, `LICENSE`: full patch inventory, release history, and Apache-2.0 attribution
