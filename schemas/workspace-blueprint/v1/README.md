# WorkspaceBlueprint v1 — schemas and conformance fixtures

The machine copy of [HIP-1471](../../../HIPs/hip-1471-workspace-blueprint.md).

    workspace-blueprint.schema.json   the blueprint (structure; HIP-1471 §4 adds the cross-reference rules)
    policy-layers.schema.json         the layers effective policy is computed from (§8)
    plan.schema.json                  what plan returns and apply takes (§9.2)
    export.schema.json                manifest.json of an export archive (§13)
    secret-shapes.json                credential patterns rejected with WB006, and their vectors (§6)
    fixtures/valid/                   blueprints that MUST validate
    fixtures/invalid/<CODE>-*.json    files that MUST fail with CODE, judged on the raw text
    fixtures/digest-vectors.json      canonical bytes, digests and apply keys every runtime MUST reproduce
    fixtures/policy/                  layers and the effective policy they MUST produce, or the error
    fixtures/merge/                   base, local, target and the merge they MUST produce (§10)
    fixtures/plan/                    plan inputs and the exact plan and plan digest, or the error (§9.2)
    fixtures/migrate/                 records before and after a migration chain (§11)
    fixtures/export/<name>/           an unpacked export archive that MUST verify (§13)

Run the suite:

    python3 scripts/test-workspace-blueprint.py
    node scripts/test-workspace-blueprint-digest.mjs

The listing and weight digests inside the example blueprints are fixture values:
each is `sha256("fixture:" + <what it names>)`, well-formed but not the hash of a
published artifact. They test the contract's shape and determinism; resolving a
digest against the market or a weights mirror is the runtime's job.
