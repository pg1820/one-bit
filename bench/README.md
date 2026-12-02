# Timing the published prover (21 November 2026)

What was done: the published Longfellow code was compiled in the project's cloud workspace and its own
benchmarks were run. Nothing here is a benchmark of the extended ONE BIT circuit, which was not built.

## Machine and code

| Item | Value |
|---|---|
| Machine | cloud VM, 2 virtual cores, Intel Xeon 2.10 GHz, 7 GB RAM, Ubuntu 24.04; one thread per run |
| Compiler | clang 18.1.3, CMake 3.28.3, Release build |
| Code | github.com/longfellow-zk/longfellow-zk, commit `1424f50e4eacd50354f6743e57fb7a3a390ca7d7` (19 Nov 2026), C++ library in `lib/` |
| Circuit | `longfellow-libzk-v1`, version 7 (the deployed one), one and two attributes |
| Issuer hiding | github.com/thibmeu/longfellow-zk, branch `hidden-issuer-poc`, commit `4e2f6dd485a3a043e0b39d7462f173f9a6795bd3` (18 Jun 2026) |
| Libraries built from source | zstd `6db854c`, googletest `a46a601`, google/benchmark `3a62735` |

`build_as_run.sh` is the build script as it was run (paths are those of the workspace).
`benchmark_additions.patch` is the only change made to the published code: a counter that prints the proof
size, and a copy of the mdoc benchmark for the published two-attribute circuit.

## Results

| Run | Log | Prove | Verify | Proof |
|---|---|---|---|---|
| Deployed statement, one attribute (`BM_MdocProver`, `BM_MdocVerifier`), 15 runs | `head_mdoc_benchmark.txt` | median 763 ms (650 to 923) | median 404 ms (333 to 469) | 359.5 to 361.3 kB |
| Published two-attribute circuit (`BM_MdocProver2`, `BM_MdocVerifier2`), 15 runs | `head_mdoc_benchmark.txt` | median 922 ms (798 to 1054) | median 399 ms (333 to 466) | 358.9 to 361.5 kB |
| SHA-256 circuit (`BM_ShaZK_fp2_128`), 5 runs each | `head_sha256_benchmark.txt` | 1 block 14.7 ms, 32 blocks 321 ms: 9.9 ms per extra block | | |
| Issuer hiding, signature circuit only, one run each | `poc_issuer_hiding_eval.txt` | revealed issuer 166 ms; hidden among 50: 182 ms | 83 ms; 111 ms | 434,464 B in both cases |
| Issuer hiding, full presentation of the proof of concept | `poc_merged_credential.txt` | about 0.68 s | about 0.27 s | 877,184 B |

Wire counts of the signature circuit: 223,876 with the issuer revealed, 224,204 with the issuer hidden
among 50 keys (328 more). Across N = 1, 2, 3, 10, 50 the proving time moved between 162 and 198 ms with
no trend, so the difference is inside the run-to-run noise of this machine.

The proof of concept uses its own test parameters and two separate proofs, so its absolute figures
(877 kB) are not comparable with the deployed circuit (360 kB). Only the difference between "revealed" and
"hidden" is used in the report.

An earlier run of the one-attribute benchmark alone, before the two-attribute benchmark was added, gave
medians of 732 ms and 372 ms. The spread between the two runs (about 5 to 10 percent) is the noise of a
shared cloud machine.

## How the report uses these numbers

- Baseline, measured: 0.76 s to prove, 0.40 s to verify, 0.36 MB.
- ONE BIT opens two items (birth_date and holder_commitment), like the two-attribute circuit: 0.92 s here,
  21 percent more than the one-attribute circuit.
- The commitment and the nullifier need about three more SHA-256 blocks: about 30 ms here.
- Issuer hiding: no measurable cost.
- Estimate for the extended statement: (922 + 30) / 763 = 1.25 times the deployed statement. Applied to
  the published 1.17 s on a Pixel 6 Pro, that is about 1.5 s. The draft's earlier estimate was 1.3 s.
