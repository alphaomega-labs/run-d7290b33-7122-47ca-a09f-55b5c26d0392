# Contract-Core Symbolic Audit

## Theorem Audit Summary

- Contract composition: supported, 40/40 positive cases passed, 280 negative witnesses retained, Wilson interval [0.9124, 1.0000].
- Memory discipline: supported, 45/45 positive cases passed, 180 negative witnesses retained, Wilson interval [0.9213, 1.0000].
- Assurance boundary: supported, 15/15 restricted typed positive cases passed, 120 negative witnesses retained, Wilson interval [0.7961, 1.0000].

## Negative Witness Families

- Contract composition: negative witnesses appear when transport becomes unsound, aggregation becomes inadmissible, or execution leaves the branch-local memory regime.
- Memory discipline: negative witnesses appear for shared mutable state, ledger-only execution, stale replay, and merge-enabled traces.
- Assurance boundary: the key negative witness is the two-node local-pass/global-fail construction, and additional witnesses appear when the target property class or the coverage premises are broadened.

The full machine-readable negative witness archive is retained separately for reproducibility. This report keeps only the scientifically relevant witness classes.

## Implementation Alignment

- Typed phase contracts: field-level support from the Quarks requirements specification.
- Validation payloads and semantic validators: field-level support from the Quarks contract registry.
- Phase manifests: field-level support from the experiment-design metadata.
- Preserved context and publication export flow: narrative support from the requirements specification and README.
- Branch-local append-only ledger and the restricted typed property class: manuscript-defined extensions retained explicitly as formal objects introduced in this work.
