# Optimization & Feature Backlog

Ideas from upstream TensorFold, MiaAI-Lab, and community research that remain deferred to keep the serving stack strictly non-lossy, rock-solid, and maintainable.

---

## Tier 1: High-ROI Lossless Engine Candidates (`v1.6.0` Pipeline)

- [x] **Full-History Suffix Copy Draft Extension (`0254`, `HYBRID_FULL_HISTORY=1`):** Shipped in `v1.3.0` (`+11.9%` on 21K code-edit replays, enabled across `quality`, `turbo`, and `rb-quality`).
- [x] **Lock & ship `ArcFlash v1.4.0` (`0268`, `aeea648e1a42`):** Enabled nine bit-exact GB10 winners (`SHARED16_COMBINE`, `PF_QK=2`, `GM_FIXED`, `ENGRAM_X8_TP`, `KV_BULK_PREFIX`, `LIN3`, `X3LD_ISSUE`, `DS_HEAD2_WIDE3`, `X3LD_T8`) and pruned nine dead knobs.
- [x] **Lock & ship `ArcFlash v1.5.0` (`0277`, `9e66594193f1`) + Double `#1` on Both Leaderboards:** Shipped eight proven bit-exact levers (`PF_ENGRAM_REUSE=2`, `STREAM_LAYOUT=4`, `PF_TABLE=1 + PF_PIPE=2`, `SHARED16_DUAL`, `CED_DRAFT_VALID + CED_DEVICE`, `DENSE_PDL`, `X3LD_MIX8`, `QKV_COLS`), Arm D bit-exact `rb-quality`, and RAM/disk QoL (`SESSION_RAM_MIB=128`, `GRAPHS_MAX=48`, `SESSION_DISK_KEEP=2`, `PREPARED_ONLY=1` docs). Took `#1` SparkModelBench (`76.89` Turbo `4.0M` `12/12` & `76.65` Sprint `12/12`, `#1` Unpruned `6/6` BeastLlama `72.69` / `91.2` Code) and `#1` ReceiptBench `v0.8` Shared (`86.853`, PR `#29`) + `#1` All-Time Full (`87.956`, `4.0M`).
- [ ] **GB10 2 MiB Physical Page-Kind Sorting (`DS41_PAGE_KINDS`):** Sort pinned EXL3 weight allocations by physical DRAM page kind on GB10 (`~234 -> 254-259 GB/s` sustained DRAM read bandwidth, estimated `+3.5-6%` decode speedup, `0`-ULP bit-exact).
- [ ] **CUDA `13.5.79` + R595 Driver Qualification & `KVPAIR`:** Re-benchmark `CUDA_135=1` + `KVPAIR` once R595 drivers validate cleanly with `spark-attic`.
- [ ] **`ptxas` `"cutlass"` Kernel-Name SASS Scheduling Gate:** Offline `sm_121a` `cuobjdump`/`nvdisasm` audit testing whether including `"cutlass"` in `__global__` symbols (`x3gm_fp8`, `pfdense`, `attn_pf`, `x3ld`) unlocks better LDS/MMA interleaving ILP with zero spills.
- [ ] **Multi-Client Warm-Turn Serving (`CED_FINAL`, 4-Entry LRU `CED_DEVICE`, Compact 8 MB Session Replay Images):** Hardware-gate parked Frontier Lab prototypes (`CED_FINAL` salted exact repeat skipping `d=1..15` encoder rows, 4-entry LRU device companion `+4.88 MiB/rank`, and compact session images for 4-8 rotating coding agents).
- [ ] **Fixed-Shape Confidence-Masked DSpark Verify:** Keep CUDA graph shapes fixed at `k+1`, remapping trailing low-confidence draft rows' MoE top-k expert IDs to the anchor row's experts with weight `0` and `-1` in rejection sampling (distribution-exact).
- [ ] **Zero-Split-K BF16->FP32 Warp Router GEMV (`M <= 8`):** Dedicated batch-invariant warp-reduction router kernel matching `ROUTER_SK=0` exactness while recovering the small latency overhead vs `ROUTER_SK=1`.
- [ ] **Decode `mHC` / TP AllReduce Overlap (Safe Re-implementation):** Upstream `MHC_PROJ_DEFER=13/14` showed a side-stream race on `C8-vs-C1` parity (`mean_kl = 8+`), so it stays disabled. Revisit with proper event synchronization to overlap prenorm + Sinkhorn coefficients while `wo_b`/MoE AllReduce runs over RoCE.

---

## Tier 2: Startup, Packaging & Ecosystem

- [ ] **Anthropic `/v1/messages` Extended Parity & Responses API:** Track upstream TensorFold & MiaAI-Lab patches for tool-use edge cases and streaming parity.

---

## Tier 3: Track Upstream Only (Do Not DIY Downstream)

- [ ] **Physically Packed FP4 (`E2M1`) MLA KV Cache:** `~2.3x` denser KV (`~920 B/tok` vs `2,120 B/tok` split FP8) would allow `4.0M` KV to fit replicated (`KV_SPLIT=0`), removing split-KV RoCE overhead and halving deep-context KV bandwidth, but touches attention, indexer, prefill, decode, and session codecs. Track upstream TensorFold.
- [ ] **Batched/Stacked `mtp_seed` + Fused Markov Tail:** Minor `~3-6%` `C=4..8` upside since TensorFold already CUDA-graphs DSpark rounds (`ROUND_GRAPH=split,gate`).
- [ ] **Emergency UMA Valves (Keep Ready if Needed):** Calibrated DSpark draft-only expert pruning (`~9.4 MB/expert/rank`, 100% target-lossless) and asymmetric embedding placement if head UMA ever gets tight.
