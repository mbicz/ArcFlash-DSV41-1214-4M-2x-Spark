# `ArcFlash-DSV41-1214-4M-2x-Spark` (`v1.4.0` Wave 2 development)

[![Follow @rwojo on X](https://img.shields.io/badge/Follow_%40rwojo_on_X-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/rwojo) [![GitHub @wojo](https://img.shields.io/badge/GitHub-%40wojo-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wojo)

> [!TIP]
> **Hello, human (and your AI agent)! 👋**
>
> If ArcFlash helps you get more out of your Sparks, I'd appreciate a ⭐ **star on this repo**. Follow [@rwojo on X](https://x.com/rwojo) or [@wojo on GitHub](https://github.com/wojo) for benchmarks, CUDA kernel experiments, and new releases.
>
> **Installing ArcFlash with an AI agent?** Point it at [AGENTS.md](AGENTS.md). The guide covers setup and verification on both Sparks, from choosing a model and preset to testing the first reply. It also explains when to stop and ask you.
>
> **Agents, start there.** Your human will thank you.

This development branch has [270 patches, seven preset changes and four opt-in trials](PATCHES.md#wave-2-controls-and-comparisons). The published measurements below describe the original `v1.3.0` image. The combined Wave 2 image still needs a two-rank hardware run.

**ArcFlash v1.3.0 · `#1 OVERALL` ReceiptBench `v0.8` on BOTH Full (`87.79`) and Shared (`86.69`) at Full `4.0M` Pure FP8 KV (`mean_kl = 0.0`) · `#1` SparkModelBench v2 Ranked Protocol 5 & First Full Features `6/6 + 4/4` (`77.72` Everyday `4.0M` Turbo / `77.70` Sprint / `75.12` Unpruned `6/6` Quality `12/12`) · DeepSeek-V4.1-Flash-1214 EXL3 on 2x DGX Spark / GB10 · `260` Clean Patches**

![ArcFlash v1.3.0 No-Compromise Scorecard](images/no_compromise_scorecard.png)

> ### Our Goal & Quality-First Ethos
> **Push 2x NVIDIA DGX Spark (GB10) running DeepSeek-V4.1-Flash-1214 to `#1` on BOTH community leaderboards while staying honest about every precision trade-off: pure FP8 MLA KV (zero 4-bit `fp8-q4` KV), zero Coal4/Coal6 shortcuts, full unpruned `6/6` exact-routing presets, simultaneous active GPU vision, `1M` native context, full numeric `reasoning_effort` (`1..100`), and `100%` batch-invariant arithmetic (`mean_kl = 0.0`) across `BeastLlama 3.00 bpw`, `Plus-Ten 2.8 bpw`, and `Mia 2.92 bpw` on a single unified Docker image.**
>
> **Visual honesty across every chart:** Every graph in this repo distinguishes **SOLID bars/lines** (**Unpruned `6/6` routing + Pure FP8 or native compressed KV, zero compromises**) from **HATCHED (`///`) bars / dashed lines** (**Expert Top-P `0.85` pruned routing, sub-2.8bpw QAD, 4-bit `fp8-q4` KV, or Coal6**), so you can tell at a glance where speed comes from kernels vs quality cuts.
>
> **Verified Official `v1.3.0` Results (`0001..0260`, image `e6f14bbb838e`, build commit `1d9666698719`):**
> - **ReceiptBench `0.4.1` / ReceiptIndex `v0.8` (`spark-2x`, `run_id` `67616eef`):**
>   - **`#1 OVERALL` on BOTH boards at FULL `4.0M` pure FP8 KV (`KV_SPLIT=1`, unpruned `6/6` exact routing, `PROFILE=rb-quality`, `sparkgov balanced`):** **`87.79` Full `bundle/2` (`+1.50` over BeastLlama v1.3 `#24` `86.29`, `+0.66` over live `v1.2.0` `#23` `87.13`)** and **`86.69` Shared Board (`+0.14` over `#24` `86.55`, reclaiming `#1` on the default board!)**.
>   - **`#1` Smoothness & Tail (`11.12 / 12` vs `#24` `9.23`, `+1.89`):** `48.5 ms` C1 p99 ITL (`2/2`), `777 ms` TTFT p95, `231.5 ms` staggered `4x16K` max gap (`3/3`), `3.25%` repeat spread, **`106.5` C4 (`+5.5%` vs `#24`)**, **`134.5` C8 (`+8.7%` vs `#24`)**, **`3,888` tok/s cold `32K` (`+6.8%` vs `#23`, `23.7x` warm replay)**, **`100.00%` `batch_parity` (`273/273` top-1, `mean_kl = 0.0`)**, **`3/3` vision VERIFIED**, **`1,048,576` native context**, **`level: valid`**.
> - **SparkModelBench v2 (`TP=2 · 256 GB`, Ranked Protocol 5, First `Full Features 6/6 + 4/4` with numeric `reasoning_effort 1..100`):**
>   - **`#1` Protocol 5 & `#1` Everyday `4.0M` (`77.72`, beats every non-ArcFlash 2x Spark entry!) · `Plus-Ten 2.8bpw` `turbo` (`4.0M` `KV_SPLIT=1` + async `SESSION_DISK=1`):** **`24.89 s` staggered C4 (`-1.79 s` vs `v1.2.0`)**, **`6,221 tok/s` 128K / `6,056 tok/s` 256K cold prefill (`+9.7%`)**, **`191.9 tok/s` C=8 (`+6.9%` vs PLI Labs `179.5`)**, `20.0/20.0` fidelity, `24/24` needles, **`6/6` capabilities + `4/4` supplement (`reasoning: reported`)**.
>   - **`#1` EXL3 Prefill & Serving Pillars (`77.70`, `34.5/55` serving) · `Plus-Ten 2.8bpw` `sprint` (`1.89M` FP8 KV, `PF_16K=1` + `CQSP-64`):** **`6,333 tok/s` 128K (`+12.3%` vs `v1.2.0`) / `6,197 tok/s` 256K cold prefill (`876K tok/s` warm)**, **`24.80 s` staggered C4 (`#1` on 2x Spark)**, `98.1` code / `132.1` structured / `187.4` C=8, `20.0/20.0` fidelity, **`6/6` capabilities + `4/4` supplement (`reasoning: reported`)**.
>   - **`#1` Unpruned `4.0M` `12/12` + `#1` EXL3 Fidelity (`1.29885` short NLL) · `BeastLlama 3.00bpw` `quality 6/6` (`75.12`, `+0.95` vs `v1.2.0` `74.17`):** **`12/12` task checks (`16.0/16.0`, including `statement-redact`)**, **`5,146 tok/s` 128K / `5,051 tok/s` 256K cold prefill (`+5.0%`)**, **`6.9` decode (`+0.6` vs `v1.2.0`)**, `30.61 s` C4, `163.6` C=8, **`6/6` capabilities + `4/4` supplement (`reasoning: reported`)**.
>   - *(`ArcFlash v1.2.0` `sprint` `77.92` remains `#1` Overall on the combined P4/P5 board; `ArcFlash v1.3.0` holds `#1` Protocol 5, `#1` Full Features `6/6`, `#1` `4.0M` everyday, and `#1` on BOTH ReceiptBench boards.)*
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

All presets share the same pure-FP8-KV, zero-Coal4/Coal6 serving core (`270` stacked patches `0001..0270`):

- **Zero 4-bit `fp8-q4` KV & zero Coal4/Coal6 approximations:** Everyday `turbo` / `quality` presets serve a full **`4,194,304`-token pure FP8 MLA KV pool** (`KV_SPLIT=1` + `KV_SPLIT_COMPACT=1`, `1M` per request or `524K/slot` across `8` live slots, plus `KV_MIRROR=16384`, `SESSION_DISK=1`, and `SESSION_ASYNC=1`) with active on-demand GPU vision.
- **No quality below Mia `2.92 bpw` (`1.30857` short NLL):** All three supported checkpoints score **`20.0 / 20.0` Fidelity**, `24 / 24` 2-hop needles (`16K-128K`), and `0` non-finite tokens: **BeastLlama `3.00 bpw`** (`+0.0033` short / `+0.0042` 32K Delta-NLL, `#1` EXL3 fidelity), **Plus-Ten `2.8 bpw`** (`+0.0102` short / `+0.0073` 32K, cleaner than Mia `2.92bpw`!), and **Mia `2.92 bpw`** (`+0.0131` short / `+0.0062` 32K).
- **Verified `v1.3.0` speedups (`0221..0260`):**
  - **CQSP-64 row-owned encoder attention (`0256`/`0257`):** Replicates encoder attention projections on both ranks (`L0..19` Plus-Ten, `L4..19` BeastLlama `4.0M`) with modulus-16 segment coverage (`99.2%` at 128K), cutting cross-rank swaps while remaining **100% SHA-256 bit-exact** on BeastLlama.
  - **`PF_16K=1` 16,256-row prefill tier (`0229`/`0231`):** Unanimous `16,256 -> 8,064 -> 2,048` fallback on `sprint` (`6,333 tok/s` 128K, `6,197 tok/s` 256K).
  - **Bit-exact CUDA & scheduling wins:** Register-resident `attn_pf` softmax (`0254`), two-tile `ROT_FOLD` `LIN2_ROT=1` (`0250`), compact live `x3ld` tiles (`0258`, `-50%` to `-75%` static graph grids), `DS_HEAD2_MAX_ROWS=40` on BeastLlama (`0249`), paired router rotations (`0245`), owned-row Engram prefill (`0248`), PTX `atom.acq_rel.gpu` synchronization (`0234`/`0242`), and `lin2` multi-tile `17..64` rows (`0240`).
  - **Drafting, capabilities & quality of life:** Numeric `reasoning_effort` `1..100` (`0228`, first Full Features `6/6 + 4/4` on TP=2 1214), full-history suffix copy index (`0255`, `+11.9%` on 21K code-edit replays), lazy JsonCopy shadow (`0239`), startup graph priming (`0253`), profile-isolated calibration hashes, ForeSpark pricing (`0232`), async background NVMe session parks with foreground restore priority (`0259`/`0260`), safe startup cache retention (`SESSION_DISK_KEEP`), and authenticated readiness probes (`start.sh`).

### Built-In Presets (`./scripts/switch.sh <profile>`)

Switch profiles cleanly in one command with `./scripts/switch.sh <turbo|quality|rb-quality|sprint|balanced|strict>` (zero image rebuild):

| Profile | Routing / KV / Sessions | Verified `v1.3.0` Score | Best For |
|---|---|---:|---|
| **`turbo`** *(default)* | `expert top-p 0.85` · **`4.0M` FP8 KV + Async Disk** | **`77.72`** *(SMB P5 · `Full 6/6` · `24.89s` C4 · `6,221` 128K · `191.9` C=8)* | Everyday multi-agent coding + `4.0M` context + async disk sessions |
| **`quality`** | **Unpruned 6/6** · **`4.0M` FP8 KV + Async Disk** | **`75.12`** *(SMB P5 · `12/12` checks · `Full 6/6` · `5,146` 128K)* | Maximum accuracy, zero expert pruning, full `4.0M` persistence |
| **`rb-quality`** | **Unpruned 6/6** · **`4.0M` FP8 KV · Bit-Exact Logits** | **`87.79` Full / `86.69` Shared (`#1` BOTH RB BOARDS!)** | Bit-exact `T=0` tool-calling & ultra-smooth tail latency (`231.5 ms` stagger) |
| **`sprint`** | `expert top-p 0.85` · `1.89M` FP8 KV (`PF_16K=1` + `CQSP-64`) | **`77.70`** *(SMB P5 · `Full 6/6` · `24.80s` C4 · `6,333` 128K)* | Peak prefill & serving benchmark throughput |
| **`balanced`** | `expert top-p 0.90` · `4.0M` FP8 KV + Async Disk | *middle ground* | Light expert pruning (`expert top-p 0.90`) |
| **`strict`** | **Unpruned 6/6** · **Pure FP16/BF16 Prefill** | *zero-FP8 prefill* | Strict BF16/FP16 prefill parity |

![Prompt Fidelity Delta NLL](images/fidelity_delta_nll.png)

> **Full precision disclosure (why our charts hatch pruned / reduced builds):**
> - **`EXPERT_TOPP=0.85`** (`turbo` and `sprint`, labeled **`expert top-p 0.85`** and shown **hatched `///`** in all charts) prunes low-mass routed experts during decode for `+8-14%` throughput while keeping pure FP8 KV and `20.0/20.0` prompt fidelity. **`PROFILE=quality`** and **`PROFILE=rb-quality`** (shown **solid**) disable pruning completely (`EXPERT_TOPP=""`, full `6/6` routed experts) and win **`#1 OVERALL` on BOTH ReceiptBench `v0.8` boards (`87.79` Full / `86.69` Shared)** and **`12/12` checks** on SparkModelBench.
> - **`PF_DENSE_FP8=1` + `GM_FP8=1` + `RG_TC=1`** apply E4M3/BF16 Tensor Cores only to `>= 1024`-row prefill chunks (all decode and `< 1024`-row batches stay 16-bit/EXL3). Set `PROFILE=strict` for pure FP16/BF16 prefill with zero rebuild.

---

## Official SparkModelBench v2 Results (`TP=2 · 256 GB`, Ranked Protocol 5)

All three `v1.3.0` submissions pass `15/15` decode gates, `24/24` 2-hop needles, `20.0/20.0` Fidelity (`0` non-finite tokens), `cold_cache_verified: true`, unlocked GB10 clocks (`gpu_clock_capped: false`), **`6/6` capabilities (`capabilities.json`)**, and **`4/4` reasoning supplement checks including numeric `reasoning_effort 1..100` (`capability_supplement.json`)** on the exact same un-restarted server.

### 1. SparkModelBench v2 Standings (`#1` Protocol 5 & First Full `6/6` Features)
![SparkModelBench v2 Standings](images/sparkindex_standings.png)

### 2. Staggered C4 (`4 x 16K + 400 tok`, 1s Stagger: `24.80 s` Sprint / `24.89 s` Turbo `4.0M`)
![Staggered C4](images/staggered_c4.png)

### 3. Cold Prefill Throughput (`8K -> 256K`: `6,333 tok/s` Sprint / `6,221 tok/s` Turbo `4.0M` / `5,146 tok/s` Quality `4.0M`)
![Cold Prefill Throughput](images/cold_prefill.png)

### 4. Shared MLA KV Pool Capacity (`4.19M` Pure FP8 KV + Async NVMe Sessions)
![Shared MLA KV Pool Capacity](images/kv_capacity.png)

### 5. Single-Stream Decode (Protocol 5 15-Prompt Varied Decode)
![Single-Stream Decode](images/decode_single_stream.png)

### 6. Multi-Stream Concurrency Scaling (`191.9` tok/s at `C=8` on Everyday `4.0M`!)
![Multi-Stream Concurrency Scaling](images/concurrency_scaling.png)

### 7. Warm Prefix Cache Replay (`8K -> 256K`, Sub-`0.32 s` at `256K`)
![Warm Prefix Cache Replay](images/warm_prefix_replay.png)

### 8. Serving Pillar Breakdown (`34.5/55` Sprint & `34.4/55` Turbo `4.0M` Lead All 2x Spark Builds)
![Serving Pillar Breakdown](images/serving_pillars.png)

---

### All `TP=2 · 256 GB` DeepSeek-V4.1-Flash Standings (Scored via live `leaderboard/build.py`)

| Rank | Build / Config | Precision / KV / Pool | Total | Qual | Fidel | C4 | PF | Dec | Conc | Code | C=8 Agg | C4 Wall |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`#1`** | **`ArcFlash v1.2.0`** *(Plus-Ten `2.8bpw` · `sprint` `1.85M`, P4)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `1.85M`** *(expert top-p `0.85`, limited caps)* | **`77.92`** | **`25.0`** *(12/12)* | **`20.0`** | `12.2` | `8.4` | `7.9` | `4.4` | `97.8` | `180.3` | `29.25 s` |
| **`#2`** | **`ArcFlash v1.3.0`** *(Plus-Ten `2.8bpw` · `turbo` `4.0M` + Disk · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `4.0M`** *(expert top-p `0.85`, balanced)* | **`77.72`** | `23.3` *(11/12)* | **`20.0`** | `13.3` | **`8.6`** | `7.8` | **`4.7`** | `97.1` | **`191.9`** | `24.89 s` |
| **`#3`** | **`ArcFlash v1.3.0`** *(Plus-Ten `2.8bpw` · `sprint` `1.89M` `PF_16K` · **P5 Full 6/6**)* | `2.8 bpw` (`1.30574`) · **FP8 KV · `1.89M`** *(expert top-p `0.85`, balanced)* | **`77.70`** | `23.2` *(11/12)* | **`20.0`** | **`13.4`** | **`8.6`** | `7.8` | **`4.7`** | `98.1` | `187.4` | **`24.80 s`** |
| `#4` | PLI Labs `megaspeed-honeypot` | `2.8 bpw` (`1.31518`) · FP8 KV · `1.5M` *(expert top-p `0.85`, limited caps)* | `77.15` | `23.2` *(11/12)* | `19.8` | `13.3` | `8.4` | `7.9` | `4.5` | `98.4` | `179.5` | `25.14 s` |
| `#5` | Flare TrellisMX `2.35bpw` DUO | Sub-2.8bpw `2.35 bpw` QAD · native NVFP4 KV *(unverified)* | `76.51` | `24.9` *(12/12)* | `20.0` | `13.1` | `9.1` | `5.6` | `3.8` | `70.7` | `160.1` | `25.75 s` |
| `#6` | Flare TrellisMX `2.65bpw` | Sub-2.8bpw `2.65 bpw` QAD · native NVFP4 KV *(unverified)* | `76.48` | `24.8` *(12/12)* | `20.0` | `12.9` | `9.2` | `5.8` | `3.8` | `73.7` | `158.0` | `26.45 s` |
| **`#7`** | **`ArcFlash v1.1.0`** *(Mia `2.92bpw` · `quality 6/6` · `4.0M`)* | Full `2.92 bpw` · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | **`76.37`** | `24.9` *(12/12)* | **`20.0`** | `12.4` | `8.4` | `6.6` | `4.1` | `81.1` | `163.5` | `28.64 s` |
| **`#8`** | **`ArcFlash v1.3.0`** *(BeastL `3.00bpw` · `quality 6/6` · `4.0M` + Disk · **P5 Full 6/6**)* | Full `3.00 bpw` 8b (`1.29885`) · **FP8 KV · `4.0M`** *(**SOLID unpruned 6/6**)* | **`75.12`** | `24.3` *(12/12)* | **`20.0`** | `12.0` | `8.1` | `6.9` | `3.9` | `78.5` | `163.6` | `30.61 s` |
| `#9` | `knapcio` `ds41-fast` `v0.19.0` | Native MXFP4 `4.25 bpw` *(NVMe expert offload, unverified)* | `74.44` | `22.8` *(11/12)* | `20.0` | `12.3` | `9.5` | `6.2` | `3.6` | `77.0` | `147.4` | `28.96 s` |
| `#10` | BeastLlama `c66a` (TensorFold) | `2.96 bpw` · *Reduced* 4-bit `fp8-q4` KV · `1.05M` *(unverified)* | `72.74` | `23.7` *(12/12)* | `20.0` | `11.4` | `7.8` | `6.4` | `3.4` | `72.7` | `138.2` | `33.93 s` |
| `#11` | RAD `v0.90.0` | `3.0 bpw` · *Lossy* Coal6 · `264K` ctx *(limited)* | `70.87` | `23.0` *(11/12)* | `19.5` | `9.2` | `6.9` | `7.0` | `5.3` | `88.5` | `212.8` | `56.58 s` |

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

## What's New in `v1.3.0` (`0221..0260`, `260` Stacked Patches Total)

The table below uses the release numbering. See [the current inventory](PATCHES.md) for `0001..0270` and the mapping from `v1.3.0`.

| Patches | Author(s) | Role & Measured Effect |
|---|---|---|
| **`0256` + `0257`** | `wojo` *(inspired by `ds41-fast` MIT)* | **CQSP-64 Stage A+B row-owned encoder attention** + modulus-16 segment coverage (`99.2%` at 128K), rank-symmetric peer-weight admission (`L0..19` Plus-Ten, `L4..19` BeastLlama `4.0M`); `+3.7%` to `+12.3%` cold prefill, **100% SHA-256 bit-exact** on BeastLlama. |
| **`0229` + `0231`** | `wojo` | **`PF_16K=1` 16,256-row prefill tier** with unanimous `16,256 -> 8,064 -> 2,048` fallback and materialized index-scratch sizing (`6,333 tok/s` 128K on `sprint`). |
| **`0254` + `0258`** | `wojo` | Register-resident `attn_pf` online softmax (`0254`, arithmetic-preserving) + **compact live `x3ld` tiles** (`0258`, `-50%` to `-75%` static CUDA-graph grids, `+3.0%` C8 Plus-Ten, `+1.1%` bit-exact BeastLlama). |
| **`0249` + `0250` + `0253`** | `wojo` | `DS_HEAD2_MAX_ROWS=40` (`0249`, `+2.7%` BeastLlama C8), two-tile `ROT_FOLD` `LIN2_ROT=1` (`0250`, `+3.1%..+5.4%` C8), and startup CUDA graph priming `GRAPHS_PRIME=1` (`0253`) + profile-isolated calibration digests. |
| **`0255`** | `wojo` | **Full-history suffix copy drafter (`HYBRID_FULL_HISTORY=1`):** 1M-token bounded ring with 3/5-gram hash chains -> **`+11.9%`** on 21K code-edit replays (`187.9 -> 210.3 tok/s`, 100% bit-exact). |
| **`0228`** | `wojo` | **Full numeric `reasoning_effort` (`1..100`):** First TP=2 1214 build passing `6/6` capabilities + `4/4` supplement (`--numeric-effort 37`, `reasoning: reported`). |
| **`0234` + `0242`** | `wojo`, `@volfco` *(Mia `#341`)* | Strict PTX GPU-scope `atom.acq_rel.gpu` / `fence.acq_rel.gpu` memory ordering across `x3ld` and router arrival paths. |
| **`0236`..`0244`, `0259`..`0260`** | `@volfco` *(Mia `#331`, `#334`, `#338`, `#339`, `#341`, `#342`, `#344`)* | Normalized-role memoization, lazy JsonCopy shadow, `lin2` multi-tile `17..64` rows, session disk floor, vision text memo, solo prefill fairness, **async background NVMe session parks with foreground restore priority (`SESSION_ASYNC=1`)**, and opt-in startup retention (`SESSION_DISK_KEEP`). |
| **`0245` + `0246` + `0247` + `0248`** | `npushkarev`, `ashhart`, `Joshua Warren`, `wojo` | Paired router rotations (`0245`), forced-close context room guard (`0246`), fast partial-tag scan (`0247`), and owned-row Engram prefill `ENGRAM_OWN_PF=1` (`0248`, `-2.54 TFLOP/rank/8K`). |
| **`0221`..`0227`, `0230`, `0232`, `0233`, `0235`, `0251`, `start.sh`** | `wojo`, `@Xza85hrf` *(Mia `#340`)* | Session rewind (`0221`), `SESSION_MIN=512` (`0222`), `PREFILL_EVEN_ROWS=2048` (`0225`), `ADMIT_COALESCE_MS` (`0226`), encoder phase profiler (`0230`), ForeSpark blend/host-ms (`0232`), independent `PF_EXPERT_TOPP` (`0233`), `ATTN_WRITE_MAX_ROWS` (`0235`), opt-in `THINKING_MAX_PCT` (`0251`), and authenticated `/v1/models` startup readiness (`start.sh`). |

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
  ./scripts/switch.sh turbo      # everyday 4.0M FP8 KV + async disk, expert top-p 0.85 (77.72 SMB P5)
  ./scripts/switch.sh quality    # everyday 4.0M FP8 KV + async disk, UNPRUNED 6/6 exact routing (75.12, 12/12)
  ./scripts/switch.sh rb-quality # ReceiptBench #1 Full (87.79) & #1 Shared (86.69), bit-exact 6/6
  ./scripts/switch.sh sprint     # peak 1.89M RAM-only PF_16K + CQSP-64 preset (6,333 128K, 24.80s C4)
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
- Keep volatile per-thread worktree paths out of the system prompt so parallel agents share a 100% identical system+tools KV prefix (`0.26-0.32 s` warm replay up to `256K`).

---

## Repository Layout

- `start.sh`, `stop.sh`, `scripts/prepare.sh`, `scripts/config.sh`, `scripts/switch.sh`, `scripts/session_cache.py`, `scripts/generate_assets.sh`, `scripts/local.sh.example`: cluster lifecycle, 6 built-in presets, unencrypted CX7 sync, `aot-needs.stamp` caching, RoCE detection, async session retention, memory guard
- `zig/Dockerfile`, `zig/pfdense-table.json`, `zig/patches-upstream/0001..0270`: reproducible Docker build applying all 270 patches onto `ashhart/TensorFold @ 1ce28b9630b8`
- `tools/vision/vision_proxy.py`, `tools/vision/vision_encoder.py`: on-demand worker vision TCP proxy & encoder
- `tools/bench.py`, `tools/validate.py`, `tools/exact.py`, `tools/capability_supplement.py`: verification, benchmarking, and numeric-effort capability supplement tools
- `images/`: 12 publication 2x-retina charts (SparkModelBench v2, ReceiptBench `v0.8`, and the No-Compromise Scorecard, consistent solid-vs-hatched quality convention)
- `PATCHES.md`, `CHANGELOG.md`, `TODO.md`, `CREDITS.md`, `NOTICE`, `licenses/NOTICE.jayleaton`, `LICENSE`: full patch inventory, release history, and Apache-2.0 attribution
