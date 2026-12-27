# Optimization & Feature Backlog

Ideas from upstream TensorFold, MiaAI-Lab, and community research that remain deferred to keep the serving stack strictly non-lossy, rock-solid, and maintainable.

---

## Tier 1: High-ROI Lossless Engine Candidates (v1.4.0+ Pipeline)

- [x] **Full-History Suffix Copy Draft Extension (`0255`, `HYBRID_FULL_HISTORY=1`):** Shipped in `v1.3.0` (1M-token bounded ring with 3/5-gram hash chains, `+11.9%` on 21K code-edit replays, enabled on `quality` and `turbo`).
- [x] **Wave 2 presets** include the seven selected prefill, transport and decode optimizations. See the [control matrix](PATCHES.md#wave-2-controls-and-comparisons).
- [ ] **Verify the four Wave 2 trials** on both ranks. Record output parity at the same row schedule, throughput, latency, calibration identity and memory before changing any defaults.
- [ ] **Lossless `sm_121a` MXFP4 (`E2M1`, 4.25 bpw) for DSpark Drafter Only:** Target verifies every token (100% lossless on target output distribution), while native Blackwell block-scaled MMA cuts draft pass latency and trims draft UMA.
- [ ] **Fixed-Shape Confidence-Masked DSpark Verify:** Keep CUDA graph shapes fixed at `k+1`, remapping trailing low-confidence draft rows' MoE top-k expert IDs to the anchor row's experts with weight `0` and `-1` in rejection sampling (distribution-exact).
- [ ] **Zero-Split-K BF16->FP32 Warp Router GEMV (`M <= 8`):** Dedicated batch-invariant warp-reduction router kernel matching `ROUTER_SK=0` exactness while recovering the small latency overhead vs `ROUTER_SK=1`.
- [ ] **Decode `mHC` / TP AllReduce Overlap (Safe Re-implementation):** Upstream `MHC_PROJ_DEFER=13/14` showed a side-stream race on `C8-vs-C1` parity (`mean_kl = 8+`), so it stays disabled. Revisit with proper event synchronization to overlap prenorm + Sinkhorn coefficients while `wo_b`/MoE AllReduce runs over RoCE.

---

## Tier 2: Startup, Packaging & Ecosystem

- [ ] **Container Base / CUDA Toolchain Re-evaluation:** Current `nvcr.io/nvidia/pytorch:26.07-py3` ships CUDA `13.0` / `cuda-compat-13-3`. Re-benchmark when R595 drivers + CUDA `13.5` bring measurable `sm_121a` / cuBLASLt improvements (verify against `spark-attic` compatibility).
- [ ] **Anthropic `/v1/messages` Extended Parity & Responses API:** Track upstream TensorFold & MiaAI-Lab patches for tool-use edge cases and streaming parity.

---

## Tier 3: Track Upstream Only (Do Not DIY Downstream)

- [ ] **Physically Packed FP4 (`E2M1`) MLA KV Cache:** `~2.3x` denser KV (`~920 B/tok` vs `2,120 B/tok` split FP8) would allow `4.0M` KV to fit replicated (`KV_SPLIT=0`), removing split-KV RoCE overhead and halving deep-context KV bandwidth, but touches attention, indexer, prefill, decode, and session codecs. Track upstream TensorFold.
- [ ] **Batched/Stacked `mtp_seed` + Fused Markov Tail:** Minor `~3-6%` `C=4..8` upside since TensorFold already CUDA-graphs DSpark rounds (`ROUND_GRAPH=split,gate`).
- [ ] **Emergency UMA Valves (Keep Ready if Needed):** Calibrated DSpark draft-only expert pruning (`~9.4 MB/expert/rank`, 100% target-lossless) and asymmetric embedding placement if head UMA ever gets tight.
