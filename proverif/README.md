# Machine check of the ONE BIT presentation protocol (ProVerif 2.05)

`gen.py` writes 18 ProVerif models into `models/`, runs each one and collects the verdicts in
`results.txt`. The raw output of every run, attack traces included, is in `logs/`.

    python3 gen.py /path/to/proverif

ProVerif 2.05 was built from the source package on its authors' site
(https://bblanche.gitlabpages.inria.fr/proverif/proverif2.05.tar.gz) with OCaml 4.14.2. The whole suite
takes about 75 seconds.

## What is modelled

The presentation protocol, steps P1 to P7 of the report: the verifier's signed request, the wallet's
checks, the device signature over the transcript hash, the proof, the sealed response, and verification.
The zero-knowledge proof is an abstract constructor `zkp(randomness, witness, public input)`;
`verify` succeeds only when the witness inside the term satisfies constraints C1 to C6, and nothing can
be extracted from a proof term.

The attacker controls the network and every page other than the honest shop's. It owns a registered
verifier, a minor's valid credential with its device key, an adult's expired credential with its device
key, and the copied files of another adult's valid credential without that device key.

## Three scenarios

| Scenario | Models | Question |
|---|---|---|
| `auth_*` | 10 | Who can make the shop accept, and for which session? Secrecy, relay, session agreement, replay |
| `reuse_*` | 3 | The holder is the attacker. How many nullifiers can one credential produce? |
| `unlink_*` | 5 | Verifiers and issuers collude. Can they tell one holder presenting twice from two holders? In `unlink_dob` the issuer is honest and the verifier knows two candidate birth dates: can it tell which one is in the credential? |

Each scenario has the full protocol and controls. A control is the same model with one check or binding
removed. It is expected to fail: that shows the query can detect the attack the check is there to stop.

## Results

Full protocol: every property is proved.

| Model | Property | ProVerif |
|---|---|---|
| `auth_full` | an honest session can complete (sanity) | reachable |
| `auth_full` | the exact birth date, the seed and the device key stay secret | true |
| `auth_full` | a session opened by the attacker is never accepted | true |
| `auth_full` | an accepted session was consented to with the same origin, verifier, nonce, HPKE key and request | true |
| `auth_full` | each acceptance has its own consent (no replay) | true |
| `reuse_full` | an accepted nullifier is one of the L = 2 values derived from the committed seed | true |
| `unlink_full` | one holder presenting twice is equivalent to two holders presenting once each | equivalence true |
| `unlink_dob` | two candidate birth dates are equivalent | equivalence true |

Controls: twelve fail as they should, two still hold.

| Model | Removed | ProVerif |
|---|---|---|
| `auth_no_C1` | issuer signature check | attack: a forged credential is accepted |
| `auth_no_C2` | issuer-set membership | attack: a self-issued credential is accepted |
| `auth_no_C3` | validity check | attack: the expired credential is accepted |
| `auth_no_C4` | date comparison | attack: the minor's credential is accepted |
| `auth_no_C5` | device signature check | attack: the copied files are accepted without the device |
| `auth_no_origin_check` | the wallet's origin check only | all properties still hold |
| `auth_tau_no_origin` | the origin inside the transcript hash only | all properties still hold |
| `auth_no_origin_binding` | both of the above | attack: phishing relay into the attacker's session |
| `auth_static_request` | fresh nonce and HPKE key | attack: one response is accepted twice |
| `reuse_no_commitment` | the commitment that ties the seed to the credential | attack: a nullifier from another seed |
| `reuse_no_counter_bound` | the bound on the counter | attack: a nullifier from a new counter |
| `unlink_issuer_salt` | holder seed, replaced by a salt the issuer knows | not equivalent: issuer and verifier link the holder |
| `unlink_device_key_visible` | hiding of the device key | not equivalent |
| `unlink_issuer_key_visible` | hiding of the issuer key | not equivalent |

For the three `unlink` controls ProVerif prints "cannot be proved" together with a distinguishing test
and "A trace has been found"; that is its normal wording for an equivalence that fails.

## What the model does not cover

- The cryptography is ideal. The circuit code, the proof system's soundness and the Fiat-Shamir
  transform are outside the model.
- The platform reports the true calling origin, and the honest shop's page reaches the wallet over TLS.
- Bluetooth proximity is a distance and is not modelled. The relay excluded here is the one through a
  page; a willing adult next to a minor is outside any protocol.
- The verifier's nullifier store is not modelled. "At most L" is proved as "at most L distinct nullifiers".
- One day, one threshold, L = 2, two issuers. The equivalence models have two presentations.
- The date comparison is abstract here; it was checked exhaustively by `scripts/check_date_predicate.py`.
