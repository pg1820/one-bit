# ONE BIT: design decisions and the alternatives rejected

Project: CS-GY 6903, End-to-End Security Design, Scenario 6 (Self-Sovereign Identity).
Working mode: the question "consult at each fork, or review a complete draft?" was left unanswered, so
every decision below was made by the AI assistant on the stated assumption "draft first, review after".
Each entry names what was rejected, so that any of them can be overruled.

| # | Decision | Rejected | Why | In the report |
|---|---|---|---|---|
| D1 | Scenario 6: prove an age predicate without revealing identity | Scenario 7, post-quantum messaging (the assistant's first recommendation); Scenario 5, oblivious RAM (named as the most exotic) | The author's criteria: unique, deep, visually strong, able to earn full marks. Scenario 6 has deployed systems to validate against (Google Wallet, the EU blueprint) and four open gaps to design for | Section 7.2 |
| D2 | Keep the standard ISO/IEC 18013-5 mdoc format and its ECDSA P-256 signature; add one item (`holder_commitment`) | BBS or CL credentials; a credential built for SNARKs (zk-creds); a new issuer signature | Issuers and phone secure elements already support ECDSA P-256 and nothing else; a new scheme loses hardware binding and needs new issuing infrastructure | Sections 1.2, 5.1 |
| D3 | Transparent proof system: sumcheck with Ligero ("Longfellow"), no trusted setup | Groth16 over the ECDSA credential (Crescent: trusted setup, 1.1 GB proving key, 149.7 s of preparation per credential); STARKs (prover time and memory on a phone) | Removes a global trust assumption, proves ECDSA and SHA-256 natively, is deployed and independently analysed; the cost is a 0.2 to 0.4 MB proof on an HTTPS upload | Section 5.1, Fig. 6, Table 4 |
| D4 | Compute the predicate inside the proof on the hidden `birth_date`; thresholds only from the policy set {13, 16, 18, 21, 25, 65} | The deployed approach: an issuer-computed Boolean (`age_over_18`) revealed by an equality check | One credential answers any permitted threshold on any day, with no reissue at a birthday; a fixed policy set bounds predicate probing to log2(7) bits | Sections 4.4, 4.5 (C4), Table 3 |
| D5 | Exact-match date: the wallet answers only if the verifier's date equals its own; `thr(d, a)` with the 28 February rule | A one-day tolerance (the assistant's first draft); a verifier-stated date with no check | A tolerance lets a verifier shift the threshold and a holder pass a day early. The rule was checked exhaustively: 16,249,454,760 cases, no mismatch | Sections 4.4 (P3), 6.2, Table 6 row 8 |
| D6 | Issuer hiding by one-of-n membership against an issuer set that is a public input | A public issuer key (the deployed design); a Merkle tree of issuer keys (first draft) | A plain list costs about 7 wires per key and leaves the proof size unchanged in a proof of concept with n = 50; a tree only pays off for thousands of keys | Section 4.5 (C2), Table 4, Table 6 row 6 |
| D7 | Rate limit by nullifier `N = H("OB-nul" ‖ s ‖ rp ‖ d ‖ i)`, `i < L`, with a holder-chosen seed `s` committed in one extra mdoc item | Keying the nullifier with the issuer's salt (first draft: the issuer could link); deriving it from the hardware key (no such operation exists); single-use batch attestations; no limit at all | Bounds lending and farming to L per verifier per day without giving the issuer or colluding verifiers a linking handle | Section 4.5 (C6), Section 6.1, Table 6 row 7 |
| D8 | Bind every proof to the session: transcript hash τ over origin, verifier, nonce, HPKE key and request, signed by the device key and checked inside the proof; Bluetooth proximity for cross-device use; user verification on every signature | Nonce-only binding; relying on TLS alone; no proximity check | Replay, modification, man-in-the-middle and the two remote relay variants all fail on τ or on proximity; only the adult in the room remains | Sections 3, 4.4 (P2 to P7), Fig. 3, Fig. 4 |
| D9 | Seal the response to the verifier with HPKE in addition to TLS | TLS that ends at a content network or is visible to browser extensions | Keeps the result and the proof away from intermediaries and ties the ciphertext to the session through the associated data | Section 4.4 (P6), Table 4 |
| D10 | A public, append-only, witness-cosigned log for issuer sets, circuit hashes, verifier registrations and the threshold policy; each entry signed by its own authority; tree heads signed with ECDSA P-256 and ML-DSA-65; verifiers accept nothing on a tree head older than 24 hours, wallets may cache for seven days | A signed trust list with no history; no verifier registration (the EU blueprint); circuit governance left undefined (EUDI TS13) | Makes equivocation detectable, lets wallets refuse unregistered or over-asking verifiers, and gives circuits an auditable identity | Sections 4.2, 6.1, Table 2 (A6) |
| D11 | 30-day credentials renewed on a fixed three-week schedule; optional sorted-list non-revocation proof | Status lists or online status checks (phone-home); long-lived credentials | Short life bounds theft and error without the issuer ever seeing where a credential is used; fixed renewal leaks nothing through timing | Sections 4.3, 4.6 |
| D12 | Hybrid post-quantum transport now (X25519MLKEM768); staged migration for signatures | Waiting; moving credentials to post-quantum signatures today | Recorded traffic is the urgent exposure; secure hardware and audited circuits for ML-DSA do not exist yet, so signatures move in stages | Section 4.6, Table 4 |
| D13 | No fallback to a plain, linkable mdoc presentation | The EU blueprint's fallback | A fallback is a downgrade path; the cost is that phones unable to prove are excluded | Table 3 (Downgrade) |

## Limits that the report states

- The extended circuit (C2, C4, C6 added to the deployed mdoc circuit) was not built. Its cost is an estimate
  from parts that were measured: the published one- and two-attribute circuits, the SHA-256 circuit and the
  issuer-hiding proof of concept (see `bench/README.md`).
- The protocol was machine-checked with ProVerif 2.05 in a symbolic model (see `proverif/README.md`). That
  model assumes ideal cryptography, an honest platform and TLS to the shop's page. It does not cover the
  circuit code, Bluetooth distance or the nullifier store.
- A willing adult next to a minor defeats any age check. The design only limits how far that scales.

## What the checks changed (after the first draft)

| Before | After |
|---|---|
| "No symbolic verifier could be installed" | ProVerif built from its authors' source package; 18 models run |
| Each binding assumed necessary on its own | The origin is bound twice (wallet check and transcript hash); either alone suffices |
| Extensions estimated at about 0.1 s on a phone, 1.3 s in total | Two-attribute circuit measured 21 percent slower than one-attribute; estimate raised to about 1.5 s |

## Corrections after the independent audit (2 and 3 December 2026)

The finished report and the project files were audited by a second AI agent that took no part in the drafting.
Its first pass raised seven points. Each was tested against the text, all seven held, and all seven are
corrected. They are rows 12 to 18 of Table 7 in the report. A second pass, on the corrected report, raised five
more; they are listed in the last section of this file and are rows 19 to 23.

| Before | After | In the report |
|---|---|---|
| Verifiers could run on a seven-day cache, yet a stolen issuer key was said to be gone within 24 hours | A verifier accepts nothing on a tree head older than 24 hours; wallets keep seven days. After a compromise the old issuer set is dropped at once, so the key is gone everywhere within a day. A registry outage stops verifiers after a day | Sections 4.2, 4.6, 6.1 |
| The registry was "trusted for availability only" | Each entry is signed by the authority that answers for it (trusted-list operators, the scheme's governing body, a registrar). Witnesses vouch for the log's history, not for its entries. A wrong entry is public and attributable, not prevented | Section 4.2, Table 2 (A6), Table 3, Figure 2 |
| The credential was called an "ordinary" licence, and without the extra item "only R6 is lost" | A standard mdoc with one item added. A credential without the item fails C6 and needs a separate suite without C6, which gives up R6 | Abstract, Sections 1.2, 6.4 |
| P7 checked the nullifier, then recorded it | One atomic step on the single store shared by all the verifier's servers retires the nonce and inserts the unseen nullifier | Sections 4.4 (P7), 6.1, Table 3 |
| A verifier could name any logged issuer set | One issuer set per trust framework; a registration names the set its verifier may request and the wallet refuses any other | Sections 4.2, 4.4 (P3) |
| Tabulating birth-date hashes was listed as meet-in-the-middle | The row names both attacks: meet-in-the-middle on stacked ciphers, and the dictionary attack on a short secret | Table 3 |
| "The proximity check stops a remote helper" | It stops a helper who is only sent the QR code; a relayed radio link is listed as residual risk. Figure 3 already showed the forwarded-QR case (its direction of listening was corrected in the second pass) | Section 3, Table 3 |

## Page design and print (3 December 2026)

The author rejected the first page design: the print was not crisp and the pages did not look like a publication.

| Before | After |
|---|---|
| One column; tables in 7.8 to 7.9 pt | Two columns; tables and captions in 8.5 pt, references in 8.2 pt |
| Figures used transparency for shadows and sheen, which a printer has to flatten into an image | No transparency anywhere: every shadow and sheen is an opaque colour blended in advance (`figs/figkit.py`). The PDF contains no soft masks, no transparency groups and no raster images |
| Off-black text and pale grey hairlines, which a laser printer renders as dots | Text and table rules in pure black; section rules in solid navy |
| Title page: title, abstract and a list of sections | Title page: title, the opening figure, the abstract, the page range of each grading criterion and five key numbers |

The content of the report is unchanged, with these exceptions: one sentence in Section 7.2 and step 12 of
Figure 7 record this rejection; constraint C5, the captions of Tables 3 and 5 and two sentences (Sections 4.6
and 5.1) are reworded so that no line breaks badly; the title page gains the key numbers and the page ranges.
A word-by-word comparison of the two sets of sources shows no other difference.

## Second audit pass (3 December 2026)

The second agent read the corrected report and raised five further points. The two technical ones were checked
against the sources (see `research_notes.md`, section F); all five held and are corrected.

| Before | After | In the report |
|---|---|---|
| Figure 3, middle panel: "the phone must first hear the laptop over Bluetooth" | "the laptop must first hear the phone": in the FIDO Proximity Exchange Protocol the phone sends the Bluetooth advertisement and the laptop scans for it | Figure 3 |
| "The issuer signs H(MSO)" read as a signature over the bare object | The issuer's signature is a COSE signature with the encoded MSO as payload; H(MSO), and H(DA(tau)) in C5, are defined as shorthand for the hash of the COSE `Sig_structure` | Section 4.1 |
| "a compromised key is gone everywhere within a day" | "within a day of its withdrawal being logged": the 24 hours run from the log entry | Section 4.6 |
| "which makes the credential issuer-hiding"; the abstract said the verifier does not learn "the issuer" | The issuer is hidden among the members of the registered set, and a set of one hides nothing; the abstract and Section 1.2 say "which issuer signed" | Section 4.5, abstract, Section 1.2 |
| Predicate probing: "at most 2.8 bits, if sessions are linked otherwise" | At most 2.8 bits per date; linked checks over several days reveal a birthday, as Section 6.4 already said | Table 3 |

Section 7 follows: Table 7 has 23 rows, Figure 7 shows the audit as two passes, and the text counts twelve
audit points. Figure 7 now sits at the top of the page on which Section 7 begins.
