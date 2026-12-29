# Credits & Attribution

**`wojo/ArcFlash-DSV41-1214-4M-2x-Spark`** (`v1.4.0`, Apache-2.0) builds on [`ashhart/TensorFold`](https://github.com/ashhart/TensorFold), [`jayleaton/deepseek-v41-tensorfold-spark`](https://github.com/jayleaton/deepseek-v41-tensorfold-spark), [`MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks`](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks) (`v1.5.2`-`v1.6.1+`), and [`ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2`](https://github.com/ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2) (PLI Labs), layering our `4.0M` pure FP8 `KV_SPLIT=1` stack, BeastLlama `8-bit` `k2=16` `.lanes` + `DS_HEAD2` support, `Plus-Ten 2.8bpw` support, `CQSP-64` row-owned encoder attention, `PF_16K` fallback, and `v1.0.0`-`v1.4.0` patches (`0001..0268`). Everything here stands on the shoulders of the open-source engineers below:

## v1.3.0 Additional Upstream & Community Credits (`0221..0260`)

- **`@volfco` (`MiaAI-Lab` PRs `#331`, `#334`, `#338`, `#339`, `#341`, `#342`, `#344`):** Normalized-role prompt memoization (`0236`), long-chat `replySpans` (`0220`/`0237`), device `top_k` preservation (`0238`), lazy JsonCopy shadow lookup (`0239`), `lin2` multi-tile `17..64` rows (`0240`), session disk reserve (`0241`), strict GPU-scope `router`/`x3ld` memory ordering (`0242`), vision text-only prompt memoization (`0243`), solo prefill fairness (`0244`), startup session cache retention (`SESSION_DISK_KEEP`, PR `#342`), and async background NVMe session parks with foreground restore priority (`0259`/`0260`, PR `#344`).
- **`@Xza85hrf` (`MiaAI-Lab` PR `#340`):** Authenticated `/v1/models` startup readiness and rank-exit liveness checks ported into `start.sh`.
- **`npushkarev` (upstream TensorFold):** Paired router rotations (`0245`).
- **`ashhart` (upstream TensorFold):** Forced-close context room guard (`0246`).
- **`Joshua Warren` (upstream TensorFold):** Fast partial-tag scan (`0247`).
- **`ds41-fast` (MIT):** Architectural inspiration for row-owned encoder attention (`CQSP-64` Stage A+B, `0256`/`0257`), and verbatim MIT-licensed GB10 2 MiB physical page-kind sorting headers (`ds41_page_sort.hpp`, `ds41_page_sort.cuh`, `ds41_sort_memory.cuh`, `knapcio/ds41-fast@2fc97f78`) integrated into TensorFold's VMM `Pack` arena (`0285`, `PAGE_SORT=1`).

## v1.2.0 Additional Upstream & Checkpoint Credits (`0203..0220`)

- **[PLI Labs (`ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2`)](https://github.com/ProprietaryLegal/DGX-2X-AmPLIfy-DeepSeek-V4.1-Flash-1214-EXL3-2xDGX-Spark-TP2)** (Apache-2.0): Upstream kernel and runtime optimizations adapted and extended for `4.0M` `KV_SPLIT=1`, native vision, and `k2=16` 8-bit heads across `0204..0219` (`PLAN_DRAW`, `ATTN_WRITE`, `ATTN_WRITE_FEW`, `ROUTER_WIDE`, `ROUTER_ROUND`, `ROUTER_OWN`, `SEARCH_FIRST`, `ENGRAM_CPU`/`SPIN_US`, `X3LD_EPI` `PD_GU`/`GU_WIDE`/`GU_FILL`, `ENDING_FIRST`/`DEBT_BOUND`, `FATE_THREADS`/`CALIB=measure`, 4-bit `PF_DENSE_FP8`, `SHORT_JOIN`, stream-ordered workspace clears, `DS_HEAD2`, and `IX_WP_KERNEL`).
- **[`Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw`](https://huggingface.co/Plus-Ten/DeepSeek-V4.1-Flash-1214-EXL3-2.8bpw)**: High-fidelity `2.8bpw` EXL3 checkpoint (`1.30574` short NLL, tighter than `2.92bpw` `1.30857`) unlocked on `ArcFlash` via 4-bit `K2=8` `PF_DENSE_FP8` (`0215`) and `DS_HEAD2` (`0218`).
- **`ajbmachon` (`TensorFold 79e082b8ae`)**: Immediate `k4Leave` workspace release on mid-prefill cancel (`0211`).

## Core Engine & Kernel Stacks

- **[`ashhart/TensorFold`](https://github.com/ashhart/TensorFold)** (`@ashhart`, Apache-2.0): native Zig + CUDA inference engine for DeepSeek-V4.1-Flash (`1ce28b9630b8` base), DSpark speculative drafting, MLA paged KV, RoCE v2 tensor parallelism, Engram streaming, and upstream non-lossy patches **`0174`** (split-KV compact union + tie agreement), **`0175`** (Engram demand-group reader priority), **`0179`** (2x TP-sharded long-context indexer selection + ATS zero-copy `embed_mmap`), and **`0246`** (forced-close context guard).
- **`PF_8K` CUDA/FP8 Optimization Stack (`zig/patches-upstream/0001..0147` + `zig/pfdense-table.json`, upstream "Wave 14.2" series)** by **Jay Leaton ([`@jayleaton`](https://github.com/jayleaton), [`jayleaton/deepseek-v41-tensorfold-spark`](https://github.com/jayleaton/deepseek-v41-tensorfold-spark) @ `5e5598003aba`, Apache-2.0)**: 8K CUDA/FP8 prefill (`PF_8K`, `ATTN_PF_CUDA`, `GM_FP8_V2`, `PF_DENSE_FP8`, `RG_TC`, `STREAM_RB=4`), workspace aliasing (`PF_WS_SHARE`), fused/split FP8-comm mHC, dual-HCA `ROCE_BULK`, `DENSE3_MINB4`, and `DRAFT_TEMP_ADAPT`. Full verbatim upstream notice preserved at [`licenses/NOTICE.jayleaton`](licenses/NOTICE.jayleaton), including:
  - **`@Haki0x`**: VL workspace sizing fix (`0146`)
  - **`unpopulist/TensorPop`**, **`kindlingai`**, and all upstream patch contributors listed in `licenses/NOTICE.jayleaton`
  - **`b12x` / RoCEnante** ([`lapp0/b12x`](https://github.com/lapp0/b12x)): CUDA/RoCE kernel techniques referenced by upstream

## Recipe Base, Checkpoints & Community Contributors

- **[`MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks`](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks)** (`v1.5.2`-`v1.6.1+`, `f8a3630`-`1035d447` & PRs `#324`/`#325`/`#327`/`#331`/`#334`/`#338`/`#339`/`#340`/`#341`/`#342`/`#344`, Apache-2.0): recipe orchestration (`start.sh`, `stop.sh`, `scripts/`, `tools/`), vision sidecar (`tools/vision/`), `2.92 bpw` EXL3 checkpoints (`Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw` stock & DERISKED), and community PR authors:
  - **`@volfco`**: Mia PRs `#331`, `#334`, `#338`, `#339`, `#341`, `#342`, `#344` (`0220`, `0236`..`0244`, `0259`..`0260`, `SESSION_DISK_KEEP`)
  - **`@Xza85hrf`**: Mia PR `#340` (`start.sh` authenticated readiness probe)
  - **`ProprietaryLegal`**: Mia PR `#324` (`0197` `GM_AHEAD`), `#325` (`0198` `ENGRAM_X8`), `#327` (`0199`-`0200` `PREPARED_READERS`/`ADMIT_READERS`)
  - **`hackenschere`**: Mia PR `#287` (`0157`), `0178` (graph-cache backoff), and PR `#314` (`0189` join forked L2 prefetch side streams)
  - **`lxman`**: Mia PRs `#273`, `#274`, `#277`, `#281`, `#292`, `#307`, `#308` (`0156`, `0158`, `0159`, `0162`, `0176`, `0177`, `0184`)
  - **`npushkarev`**: Mia PRs `#262` (`0186`), `#263` (`0187`), and upstream TensorFold `0245`
  - **`olivierzach`**: Mia PR `#285` (`0182`)
  - **`alessio-ds`**: Mia PR `#294` (`0183`)
  - **`NguyenPhan2810`**: Mia PR `#278` (`0185`)
  - **`m4rcde`**: Mia PR `#243` (`0151`)
  - **`krunkosaurus`**: Mia PRs `#239`, `#245`, `#246`, `#247` (`0153`, `0155`, `0160`, `0161`)
  - **`NiloLemos`**: Mia PR `#220` (`0154`) and `0160` (`SESSION_MARKS`)
  - **`MiaAI-Lab`**: `0148`-`0150`, `0152`, `0163`-`0165`, `0188`, `VISION_ON_WORKER=auto` (`#313`), and `fleet-doctor.py`
  - **`blaesus/dsgx10`**: credited by upstream Mia for early DGX Spark packaging & tooling
- **Random Llama Software (`randomllama/DeepSeek-V4.1-Flash-1214-BeastLlama`, MIT)**: `BeastLlama v1.0` (`3.00 bpw` EXL3 checkpoint with 8-bit `lm_head`, shared experts, and dense layers)

## Benchmarks, Ecosystem & Libraries

- **[SparkModelBench](https://sparkmodelbench.com)** (Enntity) & **Alex Ellis / OpenFaaS Ltd** ([`alexellis/rigmark`](https://github.com/alexellis/rigmark), [`alexellis/rigmark-quality`](https://github.com/alexellis/rigmark-quality)): standardized 7-lane serving, fidelity, staggered C4, 2-hop needle, and quality benchmark suite (`SparkIndex 2.3`, Ranked Protocol 5)
- **[ReceiptBench](https://receiptbench.dev)** (`0.4.1`, `ReceiptIndex v0.8`): signed multi-pillar accuracy, safety, tail-latency smoothness, batch-parity, vision, and `1M`-context verification suite
- **[`bertholomus/spark-attic`](https://github.com/bertholomus/spark-attic)**: optional GB10 display carveout lending (`~2 GiB` per node into the KV pool)
- **DeepSeek (`deepseek-ai/DeepSeek-V4.1-Flash-1214`)**: base model weights, Engram tables, and reference vision encoder (MIT)
- **turboderp / ExLlamaV3 (`turboderp-org/exllamav3`)**: EXL3 quantization format & kernels (MIT)
- **`mlc-ai/xgrammar`** (`v0.2.8`): structured output & tool-call grammar engine (Apache-2.0)
- **`libjpeg-turbo`** (BSD-3-Clause / IJG / zlib) & **`libwebp`** (BSD-3-Clause): image decoding libraries in the vision container

## `ArcFlash` Engineering (`wojo`)

- **Robert Wojciechowski** (X: [`@rwojo`](https://x.com/rwojo) · GitHub: [`@wojo`](https://github.com/wojo)): patches `0166`-`0173`, `0180`-`0181`, `0190`-`0196`, `0201`-`0203`, `0221`-`0235`, `0248`-`0257`, `0260`-`0268` (`KV_SPLIT=1` + `ATTN_PF_CUDA`/`longpf`, `L20` history reuse, `KV_MIRROR` prefill + batched `emitMulti`, BeastLlama 8-bit `k2=16` `.lanes`, `CQSP-64` Stage A+B row-owned encoder attention, `PF_16K` fallback, register-resident `attn_pf` softmax, `LIN2_ROT` two-tile folded `wo_a`, compact live `x3ld` tiles, `DS_HEAD2_MAX_ROWS`, `HYBRID_FULL_HISTORY` 1M suffix index, numeric `reasoning_effort 1..100`, `GRAPHS_PRIME`, owned-row Engram prefill `ENGRAM_OWN_PF`, `SHARED16_COMBINE`, `PF_QK=2`, `GM_FIXED`, `ENGRAM_X8_TP`, `KV_BULK_PREFIX`, `LIN3`, `X3LD_ISSUE`, `DS_HEAD2_WIDE3`, `X3LD_T8`, and PTX `acq_rel` synchronization), 6 built-in presets (`turbo`/`quality`/`rb-quality`/`sprint`/`balanced`/`strict`), `scripts/switch.sh`, `scripts/session_cache.py`, unencrypted direct CX7 fabric sync + BuildKit Dockerfile, `tools/capability_supplement.py`, and full SparkModelBench Protocol 5 / ReceiptBench `v0.8` verification.
