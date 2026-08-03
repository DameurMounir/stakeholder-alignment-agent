# Security and authority model

The project protects integrity and decision authority rather than claiming to
provide enterprise authentication.

## Trust zones

1. **Untrusted evidence and provider output.** Source statements may contain
   mistakes or instruction-like text. Providers may propose only typed issue,
   option and approval candidates.
2. **Deterministic control plane.** Paths, manifests, identifiers, exact quotes,
   digests, authority scopes, state transitions and exports are verified in
   ordinary code.
3. **Named human authority.** A reviewer confirms or rejects the analysis.
   Scoped approvers grant their own controls. The recorded sponsor owns the
   final decision.

## Local ledger guarantees

The SQLite demonstration uses WAL mode, immediate write transactions, unique
run and nonce constraints, digest-bound review commands, one-use nonces and a
hash-linked event sequence. Editing a stored analysis, decision or event is
detected when that record or chain is verified.

The local actor identifiers are integrity bindings for a portfolio case. They
are not identity proof, access control, legal signatures or non-repudiation.
A production system would require authenticated identities, authorization,
retention policy, encryption, audit export and operational monitoring.
