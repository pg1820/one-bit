# Research notes: verified facts and where they come from

Project: CS-GY 6903, End-to-End Security Design, Scenario 6 (Self-Sovereign Identity).
Every figure used in the report is listed here with the source it was checked against (checked 21 Nov 2026).

## A. The deployed baseline: zero-knowledge proofs over ECDSA mdoc ("Longfellow")

| Fact | Value | Source |
|---|---|---|
| Paper | M. Frigo, a. shelat, "Anonymous Credentials from ECDSA", IACR Communications in Cryptology 3(1), 2026, doi 10.62056/a3qjmpgxq; preprint ePrint 2024/2010 | https://eprint.iacr.org/2024/2010 ; EU Annex B |
| Proof system | sumcheck + Ligero, Fiat-Shamir with SHA-256, fields F_p256 and GF(2^128), no trusted setup | paper, sections 2 to 4 |
| What the mdoc circuit proves | public x = (PK_I, attr, Z, tr, time); witness = MSO (up to 2231 bytes), issuer signature, device key, device signature, validity bounds; checks issuer ECDSA signature on SHA-256(MSO), attribute digest in valueDigests, device signature on transcript, validFrom < now < validUntil | paper, Algorithm 10 (section 6.2) |
| Speed, mdoc presentation | Pixel 6 Pro: 1170 ms prove, 680 ms verify; x86: 1150 ms / 520 ms (single thread) | paper, Table 13 |
| Speed, one ECDSA proof | 60 ms (abstract); Pixel 80.5 ms prove, 8.5 ms verify | paper, abstract and Table 11 |
| SHA-256 cost | Pixel: 19.2 ms for 1 block, 517 ms for 32 blocks (about 16 ms per extra block) | paper, Table 7 |
| EU figures for the same scheme | about 800 ms on Pixel 6 Pro, about 0.6 s verification, about 400 KB proof | EUDI TS13 v1.0.1, section 3.3 |
| Proof size, one-attribute mdoc (v7) | 360,660 bytes (C++ prover test vector) | https://github.com/abetterinternet/zk-cred-longfellow/issues/234 |
| v1 vs v2 (Oct 2026), two-attribute mdoc | v1: 468 ms / 201 ms / 360,428 B; v2: 270 ms / 134 ms / 213,204 B; "indicative numbers, not a controlled benchmark"; hardware not stated | https://github.com/longfellow-zk/longfellow-zk/pull/217 |
| Experimental ML-DSA-44/65 verification circuits | added 24 Oct 2026, experimental, no numbers | same PR |
| Security level | parameters (rate 1/7, 140 queries) "target more than 115 bits of security", random-oracle model, no proximity-gap conjectures; compiled zero-knowledge is computational; no post-quantum claim | Cascudo, Hazay, Venkitasubramaniam, Yogev, "Independent Security Analysis of Longfellow ZK", Dec 2025 |
| Reviews | Trail of Bits (Aug 2025, 4.6 weeks): one under-constrained check (private length variable used instead of the public one). ISRG (D. Cook): under-constrained variables in the mdoc circuit, patched 17 Oct 2025 (v0.8.4) | https://google.github.io/longfellow-zk/docs/reviews |
| Authors' own label | "NARK instead of SNARK": prover limited to about 1 MB code and data and under 0.5 GB RAM; verifier is a website | RWC 2025 slides, https://iacr.org/submit/files/slides/2025/rwc/rwc2025/17/17_slides.pdf |
| Ligero's label | "concretely efficient zk-SNARKs that do not require a trusted setup or public-key cryptography" | Ames, Hazay, Ishai, Venkitasubramaniam, CCS 2017, abstract |
| Secure elements | support only legacy schemes such as RSA and ECDSA, no pairing-friendly curves | Frigo and shelat, introduction |
| Issuer hiding and revocation | named as extensions, no benchmarks | Frigo and shelat, section 6 |
| Issuer-hiding proof of concept | one-of-N issuer keys as public inputs, product-of-differences check; about 7 wires and 2 public inputs per key; N = 50: 224,204 wires vs 223,876, proof byte-identical in size (434,464 B), prove 184 ms vs 182 ms; "single-machine PoC measurements, not audited benchmarks" | https://github.com/thibmeu/longfellow-zk/blob/hidden-issuer-poc/lib/circuits/mdoc/HIDDEN_ISSUER.md |

## B. EU Age Verification Blueprint (ageverification.dev, 2026)

- "Zero-Knowledge Proof is now defined as the mandatory presentation mechanism, with plain mDoc presentation as fallback" (What's new, August 2026).
- Scheme: Longfellow; issuance unchanged; no trusted setup (Annex B).
- Attestation: ISO mdoc carrying `age_over_18`, calculated at enrolment; no birth date; "a new attestation is needed when the User reaches the threshold".
- Public inputs of the proof: issuer (AP) public key, session transcript, `age_over_18`, current date. The issuer key is therefore visible to the verifier.
- Batch issuance: 30 attestations recommended; validity up to 3 months; re-identification at least every 3 months; ZK presentations "MAY be reused within its validity period".
- Relying-party registration "is not required"; "no register of verifiers".
- Revocation "is not required for age verification purposes".
- Threat model: 24 threats T-01 to T-24. T-08: "A cooperating adult physically next to a minor can always pass a check for them"; the proximity check "defeats remote QR-sharing". T-13/T-14: "Digital signatures are unique byte strings". T-18: weaknesses in the ZKP mechanism.
- Deployment noted in Annex B: Google Wallet and Bumble.
- Sources: https://ageverification.dev/ ; .../av-doc-technical-specification/docs/architecture-and-technical-specifications/ ; .../annexes/annex-B/annex-B-zkp/ ; .../AV-threat-model/

## C. EUDI Wallet TS13 (v1.0.1, 30 Jan 2026)

"Specification for the implementation of Zero-Knowledge Proofs based on arithmetic circuits in the EUDI Wallet".
- Out of scope: proximity flows, pseudonyms, issuer hiding, trusted-setup solutions.
- "Current MDOC and SD-JWT standards only support equality checks" (no range predicates).
- Circuits "must be designed, implemented, and distributed with great care"; governance not defined.
- Request names `ZkSystem` = `longfellow-libzk-v1` and `circuitHash` = SHA-256 of the circuit; format `mso_mdoc_zk`.
- Revocation: signed consecutive pairs of revoked identifiers; holder proves Lid < ID < Rid.
- Source: https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts13-zksnarks.md

## D. Alternatives considered for the proof layer

| System | Figures | Source |
|---|---|---|
| Groth16 | proof = 3 group elements; verification = 3 pairings; circuit-specific trusted setup | J. Groth, EUROCRYPT 2016 |
| Crescent (Groth16 over existing credentials, BN254) | mDL circuit 2,635,013 constraints (ECDSA about 2M); prepare 149.7 s once (witness 128.8 s + prove 20.9 s); proving parameters 1.1 GB; show 42.7 ms; show proof 1727 B; verify 18.5 ms; Xeon W-2133, 6 cores; trusted setup; "privacy is perfect zero-knowledge"; soundness not post-quantum | Paquin, Policharla, Zaverucha, ePrint 2024/2013, Table 1 |
| circom-ECDSA | 140 s on one core, 973 MB trusted parameter | RWC 2025 slides |
| zk-creds (Groth16, BLS12-381) | show 143 ms (video) / 98 ms (bar, over 21); proof about 744 B; verify 3 to 5 ms; issuance from passport 1.97 s; desktop i9-11900KB; rate limit tok = PRF_rk(epoch, ctr) with ctr < N; "a passport alone lacks the secret seed" | Rosenberg, White, Garman, Miers, IEEE S&P 2023 |
| GordieHowe | ECDSA mDL presentation in 64.8 ms on four cores, 276 KiB proof | Sharp, Grubbs, ePrint 2026/2615 (abstract) |
| Vega | 1920-byte mDL: 92 ms, 108 kB proof, verify 23 ms on 16 vCPUs; its table lists Longfellow at 501 ms / 244 ms / 325 kB (1 thread) | Kaviani et al., ePrint 2025/2094 |

## E. Attack literature used in the threat model

- SNARK bugs in practice: 141 vulnerabilities; 99 in the circuit layer (70%); 95 of those under-constrained; 124 affect soundness. Chaliasos et al., USENIX Security 2024.
- Fiat-Shamir: Khovratovich, Rothblum, Soukhanov, "How to Prove False Statements: Practical Attacks on Fiat-Shamir", CRYPTO 2025 (ePrint 2025/118); extended to R1CS systems by Fenzi, ePrint 2026/1838.
- Relay ("mafia fraud"): Desmedt, Goutier, Bengio, CRYPTO '87, LNCS 293, pp. 21-39.
- n-times anonymous authentication: Camenisch, Hohenberger, Kohlweiss, Lysyanskaya, Meyerovich, ACM CCS 2006, pp. 201-210.
- Issuer hiding: Bobolz, Eidens, Krenn, Ramacher, Samelin, CANS 2021, LNCS 13099, pp. 158-178.

## F. Protocols and standards

- ISO/IEC 18013-5:2021 (mdoc, MSO, IssuerSignedItem, DeviceAuthentication).
  Clause 9.1.2.4: the issuer's signature (IssuerAuth) is a COSE_Sign1 structure whose payload is
  MobileSecurityObjectBytes. Clause 9.1.3.6: the device signature is a COSE_Sign1 with a null payload and
  DeviceAuthenticationBytes as detached content. ECDSA therefore hashes the COSE Sig_structure, not the bare
  object. Checked 3 Dec 2026 against the copy at
  https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.18013-5.2021.pdf
- OpenID for Verifiable Presentations 1.0, Final, July 2025.
- W3C Digital Credentials, Working Draft (latest 5 Nov 2026); enabled by default from Chrome 141 (3 Oct 2025) and Safari 26; cross-device flow verifies proximity over BLE.
- FIDO Proximity Exchange Protocol (PXP, formerly CTAP hybrid transport), Working Draft 17 July 2026: BLE advertisements prove proximity; extended to the Digital Credentials API.
  Section 5.4.1: the phone (the device that hosts the credential manager) transmits the BLE advertisement and
  the client platform (the laptop that shows the QR code) scans for it. Checked 3 Dec 2026 at
  https://fidoalliance.org/specs/hybrid/proximity-exchange-protocol-v1.0-wd-20260717.html
- RFC 10024 (August 2026): X25519MLKEM768 and two other hybrid groups for TLS 1.3; client share 1216 bytes for X25519MLKEM768.
- RFC 9180 (HPKE), RFC 9162 (Certificate Transparency v2), FIPS 203/204 (Aug 2024), FIPS 186-5, FIPS 180-4.
- ETSI TS 119 475 V1.2.1 (2026-03): relying-party registration certificates; Commission Implementing Regulation (EU) 2025/848.
- W3C Verifiable Credentials Data Model v2.0, Recommendation, 15 May 2025.

## G. Checks run after the first draft (21 Nov 2026)

The first draft said that no protocol verifier could be installed and that the extended circuit was not
built. The author asked whether those limits could be overcome.

### G.1 Machine check (see `proverif/`)

- GitHub release downloads and the Ubuntu package archive were blocked in the workspace. The ProVerif 2.05
  source package on its authors' site (https://bblanche.gitlabpages.inria.fr/proverif/proverif2.05.tar.gz)
  and the OCaml 4.14.2 source (https://caml.inria.fr/pub/distrib/ocaml-4.14/ocaml-4.14.2.tar.gz) were
  reachable. Both were built from source.
- Manual: B. Blanchet, B. Smyth, V. Cheval, M. Sylvestre, "ProVerif 2.05: Automatic Cryptographic Protocol
  Verifier, User Manual and Tutorial", 17 October 2023.
- 18 models, 72.7 s in total. Full protocol: secrecy of the exact birth date, seed and device key; an
  attacker-opened session is never accepted; session agreement; injective agreement (no replay); at most
  L = 2 nullifiers for a rogue holder; observational equivalence of "one holder twice" and "two holders"
  with all verifiers and both issuers colluding; equivalence of two candidate birth dates.
- Controls: removing any one of C1 to C5, the commitment or the counter bound of C6, both origin checks,
  or the fresh nonce and key yields an attack trace. Removing only one of the two origin checks does not.
  The issuer-salt nullifier, a visible device key and a visible issuer key each break the equivalence.

### G.2 Timing of the published prover (see `bench/`)

- longfellow-zk commit 1424f50 (19 Nov 2026), C++ library, circuit version 7; 2-core Xeon 2.1 GHz cloud VM.
- One attribute: prove 763 ms, verify 404 ms (medians of 15), proof about 360 kB.
- Two attributes: prove 922 ms, verify 399 ms, proof about 360 kB.
- SHA-256 circuit: 9.9 ms per extra block (14.7 ms for 1, 321 ms for 32).
- Issuer-hiding proof of concept (thibmeu, commit 4e2f6dd): 223,876 wires revealed, 224,204 hidden among 50;
  proof 434,464 B in both cases; prove 166 ms and 182 ms (single runs, inside the noise).
- New in the repository README at that commit: the Rust implementation, "Longfellow v1 is the deployed
  version", v2 "still evolving and is not final", and a Lean development for the security bounds. The
  report keeps to v1 and to the independent analysis of December 2025.

### G.3 Still not done

- The extended circuit (date comparison, issuer set, nullifier) was not built. Its cost is an estimate from
  the measured parts: two-attribute circuit plus three SHA-256 blocks, 1.25 times the deployed statement.
- The machine check covers a symbolic model with ideal cryptography. It does not cover the circuit code,
  Bluetooth distance or the verifier's nullifier store.
