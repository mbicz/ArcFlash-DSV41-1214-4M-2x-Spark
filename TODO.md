# Optimization & Feature Backlog

Ideas from upstream TensorFold, MiaAI-Lab, and community research that remain deferred to keep the serving stack strictly non-lossy, rock-solid, and maintainable.

---

## Tier 1: High-ROI Lossless Engine Candidates (`v1.6.1+` Pipeline)

- [x] **Full-History Suffix Copy Draft Extension (`0254`, `HYBRID_FULL_HISTORY=1`):** Shipped in `v1.3.0` (`+11.9%` on 21K code-edit replays, enabled across `quality`, `turbo`, and `rb-quality`).
- [x] **Lock & ship `ArcFlash v1.4.0` (`0268`, `aeea648e1a42`):** Enabled nine bit-exact GB10 winners (`SHARED16_COMBINE`, `PF_QK=2`, `GM_FIXED`, `ENGRAM_X8_TP`, `KV_BULK_PREFIX`, `LIN3`, `X3LD_ISSUE`, `DS_HEAD2_WIDE3`, `X3LD_T8`) and pruned nine dead knobs.
- [x] **Lock & ship `ArcFlash v1.5.0` (`0277`, `9e66594193f1`) + Double `#1` on Both Leaderboards:** Shipped eight proven bit-exact levers (`PF_ENGRAM_REUSE=2`, `STREAM_LAYOUT=4`, `PF_TABLE=1 + PF_PIPE=2`, `SHARED16_DUAL`, `CED_DRAFT_VALID + CED_DEVICE`, `DENSE_PDL`, `X3LD_MIX8`, `QKV_COLS`), Arm D bit-exact `rb-quality`, and RAM/disk QoL (`SESSION_RAM_MIB=128`, `GRAPHS_MAX=48`, `SESSION_DISK_KEEP=2`, `PREPARED_ONLY=1` docs).
- [x] **Lock & ship `ArcFlash v1.6.0` (`0283`, `36ebb0c9b72d`):** Shipped `COPY_REWRITE=4` (`+23.8%` code rename), `PF_EXPERT_PAIR=2` (`6,810` 128K / `6,705` 256K), plain-chat multi-way compact CED warm replay (`0282` + `0283`: `61-73 ms` warm 256K, `6.1x-6.2x` isolated chat, `2.4x` 4-client rotation, `-35.7%` snapshot RAM), `rb-quality` `128/0.50` smoothness (`191.6 ms` stagger WR -> `#1` Shared `86.922` & `#1` Full `88.221` on full-tilt `4.0M` Pure FP8 KV), and graceful `CED_DEVICE` layout guard for `PARALLEL != 1,8`. Hardware-gated and pruned `0284-cutlass-x3ld-epi` (`-0.3%..-1.2%` decode regression) and `MHC_PROJ_DEFER=13/14` (flat).
- [ ] **Native `PARALLEL=1..16` `CED_DEVICE` Support (`v1.6.1`, `0284-ced-all-slots`):** Relax `ced_reuse.zig:initWays` (`slots != 1 and slots != 8`) and `Cmd.decode` (`m[3] >= 8`) to support every `PARALLEL=1..16` natively (currently auto-disabled cleanly by `scripts/config.sh` for non-1/8 slot counts).
- [ ] **GB10 2 MiB Physical Page-Kind Sorting (`DS41_PAGE_KINDS`):** Hardware-probed on 4 KiB Linux kernel + R580 (`0` classified pages, `1.0-1.6 SD < 1.8 SD`). Parked until a future R595 / 64 KiB kernel window.
- [ ] **CUDA `13.5.79` + R595 Driver Qualification & `KVPAIR`:** Re-benchmark `CUDA_135=1` + `KVPAIR` once R595 drivers validate cleanly with `spark-attic`.
- [ ] **Fixed-Shape Confidence-Masked DSpark Verify:** Keep CUDA graph shapes fixed at `k+1`, remapping trailing low-confidence draft rows' MoE top-k expert IDs to the anchor row's experts with weight `0` and `-1` in rejection sampling (distribution-exact).
- [ ] **Zero-Split-K BF16->FP32 Warp Router GEMV (`M <= 8`):** Dedicated batch-invariant warp-reduction router kernel matching `ROUTER_SK=0` exactness while recovering the small latency overhead vs `ROUTER_SK=1`.

---

## Tier 2: Startup, Packaging & Ecosystem

- [ ] **Anthropic `/v1/messages` Extended Parity & Responses API:** Track upstream TensorFold & MiaAI-Lab patches for tool-use edge cases and streaming parity.

---

## Tier 3: Track Upstream Only (Do Not DIY Downstream)

- [ ] **Physically Packed FP4 (`E2M1`) MLA KV Cache:** `~2.3x` denser KV (`~920 B/tok` vs `2,120 B/tok` split FP8) would allow `4.0M` KV to fit replicated (`KV_SPLIT=0`), removing split-KV RoCE overhead and halving deep-context KV bandwidth, but touches attention, indexer, prefill, decode, and session codecs. Track upstream TensorFold.
- [ ] **Batched/Stacked `mtp_seed` + Fused Markov Tail:** Minor `~3-6%` `C=4..8` upside since TensorFold already CUDA-graphs DSpark rounds (`ROUND_GRAPH=split,gate`).
- [ ] **Emergency UMA Valves (Keep Ready if Needed):** Calibrated DSpark draft-only expert pruning (`~9.4 MB/expert/rank`, 100% target-lossless) and asymmetric embedding placement if head UMA ever gets tight.
