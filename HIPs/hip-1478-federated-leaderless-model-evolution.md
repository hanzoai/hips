---
hip: 1478
title: Federated, Leaderless Model Evolution
author: Hanzo AI
type: Standards Track
category: Infrastructure
status: Draft
created: 2026-12-14
requires: HIP-1334, HIP-1401, HIP-1403, HIP-1472, HIP-1473, HIP-1475
---

# HIP-1478: Federated, Leaderless Model Evolution

## Abstract

This HIP specifies a public federation profile that lets any person, organization, or autonomous research agent propose an experiment, run it on resources they control, publish reusable evidence, reproduce another participant's result, compose compatible improvements, and adopt useful results under a local policy, without one company or permanent coordinator authorizing public research. Models, kernels, memory, methods, tools, data, and evidence are all experimental objects.

It reuses the candidate, research-object, evidence, and attribution records of HIP-1401, HIP-1334, HIP-1403, and HIP-1472. It introduces no new research database, candidate identity, benchmark receipt, public API namespace, or blockchain. It defines scopes, composition rules, replication and Sybil policy, contamination controls, privacy scopes, local resource consent, milestones with acceptance gates, and a first three-peer experiment.

Status: design and implementation contract. No federation is deployed. A companion [conformance plan](../assets/hip-1478/conformance-plan.json) lists 20 cases, all `not_run`.

## Motivation

Evolutionary and autonomous-research HIPs assume managed identity and a reachable control plane. That is correct for Hanzo-operated tenants and wrong for open science: a public experiment should survive the loss of any one operator, and a discovery on one hardware profile should be reusable by others. Two receipt formats currently coexist on `main` (section 2), so even a single operator cannot yet exchange evidence across CLI and App. This HIP fixes the order of work: one evidence contract, portable bundles, leaderless exchange, composition, optional learning cohorts, durable operation.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Purpose

Enable any person, organization, or autonomous research agent to propose an experiment, execute it on resources they control, publish reusable evidence, reproduce another participant's result, compose compatible improvements, and adopt useful results without requiring one company or permanent coordinator to authorize public research.

The shared output is an expanding collection of models, kernels, knowledge, methods, tools, data, and evidence. Individual discoveries can improve many descendants. A phone build, Metal laptop build, low-memory AMD build, and high-throughput CUDA build may remain distinct while sharing discoveries.

This is an open-ended model-evolution program. Model architectures and weights are legitimate experimental objects alongside inference code, compression, programmable memory, and research strategies. A particular production release may remain frozen while research branches continue to evolve.

This document extends existing Hanzo protocol owners. It does not introduce another research database, candidate identity, benchmark receipt, public API namespace, or blockchain.

#### Design commitments

1. Public proposal, reproduction, challenge, and fork rights do not require a live connection to Hanzo Cloud.
2. Every participant controls its own execution budget, private data, keys, and adoption policy.
3. Useful work is shareable through portable artifacts and evidence, with explicit rights and attribution.
4. Publication, execution, training use, product release, and economic settlement remain separate permissions.
5. Model composition is an experiment with its own evidence. A pair of individually successful changes is not automatically a successful combination.
6. Unsuccessful and inconclusive experiments remain discoverable.
7. Different hardware, languages, and objectives receive explicit profiles rather than being collapsed into one score.
8. Independent researchers can maintain competing evaluators and release policies. A majority vote does not establish a scientific fact.
9. Existing model-safety, privacy, and operator permission boundaries are preserved during research execution.
10. Continued training is available when an experiment justifies it; it is not a prerequisite for contributing knowledge, numerical improvements, or code.

### 2. Current evidence and the immediate integration issue

Both evidence-integrity corrections are merged: CLI #176 (`hanzoai/cli`, head `9e2dc73`) and App #829 (merge head `2f89394`). Merging did not reconcile the receipt contracts. The split persists on `main`:

| Component | Receipt schema | Time unit |
|---|---|---|
| CLI #176 | `hanzo.open_science.receipt.v1` (`schema_version`, `provenance`, `samples`) | milliseconds (`_ms`) |
| App #829 | `hanzo.verification-receipt/1` (`schema`, `engine`, `model`, `suite`, `items`) | microseconds (`_us`) |

The App consumes Engine-produced verification receipts and disables full qualification suites when pinned Engine questions and graders are unavailable.

These interfaces do not establish one cross-language receipt contract. Separate passing test suites do not prove interoperability. A shared Engine-generated fixture, exact schema-version validation, common nullability and units, canonical digest rules, and explicit migration handling are the first integration gate (Milestone 0, still open).

The App receipt includes a content digest. A digest is not an independently authenticated verifier signature. Syntax that resembles a SHA-256 digest also does not prove that the digest identifies the actually loaded model. Artifact identity MUST be established by the Engine's verified file or sharded-manifest hashing and by independent reproduction where the claim requires it.

This HIP does not assert that a public peer protocol is running, that either receipt is deployed to a release channel, or that model qualification is complete.

### 3. Reuse the existing Hanzo architecture

| Existing protocol or component | Reuse | Federation extension needed |
|---|---|---|
| HIP-1401 Evolutionary Candidate & Population Protocol | Immutable EvolutionCandidate, parent DAG, compatible crossover, typed mutation surfaces, Pareto archives, Python/Rust contract | Peer discovery, portable author identity, independent policy-derived archives and migration |
| HIP-1334 Unified Research Runtime | Dataset, Artifact, Run, Evaluation, Claim, Gate, Comparison, lineage and purpose restrictions | Portable signed replication and import/export of the same logical objects |
| HIP-1403 Autonomous Scientific Research | Preregistration, independent replay, negative results, counterevidence, durable campaigns, strategy evolution | Campaigns that survive loss of a specific Cloud controller and support multiple independent custodians |
| HIP-1333 Train | Model/training compatibility, distributed jobs, data rights and resource accounting | Optional peer training cohorts with defined membership, staleness and recovery contracts |
| HIP-1472 Factory and PoUI | Eight contribution classes, independent verification, attribution separated from authority and settlement | Independently operated verifiers and portable evidence; no automatic authority from reputation |
| HIP-1473 Mesh | Artifact placement, replication, scoped knowledge and resource discovery | Peer-owned discovery and replication without one mandatory enrollment authority |
| HIP-1475 Opt-In Compute Sharing | Default-off participation, quotas, pause/revoke, separation of public and private workloads | Public peer mode that does not require a live api.hanzo.ai request |
| HIP-0512 Evidence Plane | Recording, publishing, and permission to train are separate | Preserve these distinctions during federation |
| Hanzo ML and canonical DSL | Portable numerical operators and backend-specific lowering | Shared kernel experiments, target profiles, reproducible dispatch receipts |
| Hanzo Engine, node and Tasks | Execution, measurements, resource admission, durable managed jobs | Local research agents that can exchange public work with peers |
| Hanzo Factory / CD | Qualification and release of Hanzo-operated services | Consume peer evidence without becoming the sole authority over public research |

The listed evolutionary and federation-oriented HIPs are primarily Draft specifications. HIP-1334 explicitly distinguishes partial implementation from proposed contracts. Their existence is not a deployment receipt.

HIP-1475 currently requires control-plane calls to api.hanzo.ai and IAM plus device signatures. HIP-1334 and HIP-1472 also contain managed-identity authority requirements. A genuinely leaderless public mode therefore needs explicit normative amendments. Existing managed tenant and production permissions must not be silently weakened to create that mode.

#### Proposed normative profile

Add a public federation profile across the existing owners:

- Public peer identity is independently verifiable under a versioned key and signature policy. Reuse Hanzo's existing identity and signature standards; specify offline validation and key rotation rather than inventing a second account system.
- Public research-object exchange can operate directly between peers.
- IAM continues to govern Hanzo-managed private tenants, funded managed resources, and production actions.
- A self-hosted peer can operate without joining the commercial control plane.
- A bridge may mirror permitted public records into the existing /v1/research surfaces. It is a materialized view and access gateway, not a prerequisite for peer progress.
- Software and model release authority remains scoped to the operator that owns the deployment. Public discoveries do not grant rights over another operator's machines.

### 4. What evolves

A deployed capability should be represented by a reproducible manifest binding:

- Base weights, tensor schema and architecture.
- Tokenizer and preprocessing.
- Adapters and sparse/low-rank edits.
- PLE/ngram and retrieval-bank revisions.
- Quantization and rotation layouts.
- Runtime, compiler, numerical kernels and dispatch policy.
- KV/GDN state formats, cache policy and routing configuration.
- Harness, tool interface, sampling settings and evaluation policy.

These components can evolve independently and then be tested together. A model name alone is not the identity of an experiment.

| Contribution family | Examples | Transfer and qualification |
|---|---|---|
| Programmable knowledge | Public code facts, AST references, sourced memory entries, multilingual knowledge packs | Content-addressed, rights-cleared, scoped records; retrieval and grounding tests |
| Kernel and compiler improvements | Ternary GEMM, NVFP4 lowering, fused GDN, attention, shape dispatch, compiler schedules | Canonical DSL source; numerical parity, bounds, dispatch and end-to-end performance |
| Compression and representation | Quantization, outlier retention, rotations, low-rank plus sparse residuals | Bind exact input/output representations; evaluate behavior and memory, not only tensor similarity |
| Inference algorithms | Speculation, adaptive verification blocks, prefix reuse, recurrent compute, KV compression | Matched requests with correctness, quality, latency and memory accounting |
| Weight edits | Locality-constrained updates, covariance/null-space projection, task vectors | Bind exact base and affected modules; evaluate regressions and compositions |
| Adapters | Task or language specialization | Compatible cohorts or independently routable modules; test routing and cache isolation |
| Architecture | Attention variants, sparse expert topology, memory modules, recurrent depth | New lineage branch and forward contract; no implicit cross-architecture tensor merge |
| Data and executable examples | Licensed tasks, tests, verified solutions and tool traces | Source rights, deduplication, purpose labels and contamination checks |
| Training and optimizers | Distillation, supervised adapters, compressed/gossip updates, optional objective-specific RL | Explicit training permission, common protocol, bounded budget and independent before/after evaluation |
| Evaluators and counterexamples | New tests, multilingual factual checks, failure cases, adversarial inputs | Versioned evaluator contribution; cannot alter the gate judging its own candidate |
| Research strategies | Mutation selection, multi-fidelity search, surrogates, population diversity | Separate meta-development and meta-qualification problems; matched total budgets |
| Infrastructure | Scheduling, fault recovery, storage, communication and resource admission | Failure injection, local permission enforcement, data integrity and reproducibility |

Personal identity facts and confidential organizational knowledge do not automatically belong in the public base. They can remain local banks or adapters. Share generalized improvements only with explicit rights and consent.

### 5. Leaderless means independent progress and adoption

The system needs coordination, but no permanent global scheduler, authorizer, validator, or model owner is necessary for public experiments to proceed.

#### Peer behavior

1. Discover public candidate and study manifests through several bootstrap paths, mirrors, local peers or offline import.
2. Choose work locally according to capabilities, interests, rights, resource limits and expected value.
3. Execute in an isolated environment with locally granted resources.
4. Publish or retain the result according to the operator's consent.
5. Exchange signed references to existing research objects.
6. Reproduce another result or challenge it with a counterexample.
7. Compute a local view of which candidates satisfy a chosen acceptance policy.
8. Adopt, compose, fork or decline candidates.

Bootstrap nodes are replaceable discovery aids. They must not possess a unique authorization key or be required for every subsequent message.

#### Data plane

Store immutable content-addressed manifests, candidate parents, code, public artifacts, receipts, independent attestations, challenges and retractions. Exchange small references first, then fetch authorized payloads with bounded size, bandwidth and storage.

Reuse the existing candidate identity and canonical encoding rules. Do not silently rehash historical versions. Candidate bytes, raw measurements and signatures have distinct canonicalization and integrity boundaries; those boundaries must be covered by shared fixtures.

The event projection needs semantic equivalents of:

- Proposal and experiment preregistration.
- Run completion, failure or partial completion.
- Independent replication.
- Counterevidence and retraction.
- Candidate composition or migration.
- Local adoption under a named policy.

These are mappings onto the existing HIP-1334/HIP-1401 records and events. New event names, if any are needed, belong in their versioned registries.

Transport should tolerate duplicate delivery, out-of-order delivery and partitions. Unknown dependencies are pending, not silently accepted. A content hash with different bytes is an integrity failure. Replaying the same event is a no-op for credit and logical completion.

A replicated set can converge on the same evidence after receiving the same events. This does not establish consensus about scientific truth. Model parameters are not a CRDT. Peers can legitimately apply different adoption policies to the same evidence.

Reference: https://arxiv.org/abs/1805.06358

#### Release views

Maintain separate profiles such as mobile/low-memory, Metal, AMD, CUDA/Blackwell, long-context, coding and multilingual capability. A candidate may qualify for one profile and fail another.

An adoption decision binds candidate ID, full evidence snapshot, policy hash, evaluator versions and hardware/task profile. Given the same evidence and deterministic policy, peers should obtain the same decision. Under a partition, their evidence may differ; the UI must show that rather than manufacture agreement.

If a community wants one named reference release, it needs a separately specified certification or consensus policy. Its trust assumptions, independent operators, key rotation, dispute handling and fork path must be explicit. Local adoption can remain leaderless even when a reference channel uses a committee.

### 6. The scientific loop

Use an asynchronous island model for research:

- Each participant maintains its own bounded population of ideas.
- Islands can specialize by hardware, task, language or optimization technique.
- Periodically exchange a small set of useful candidates and complete evidence.
- Re-evaluate migrants in the receiving island's context.
- Preserve both high-performing candidates and diverse candidates that explore under-covered areas.
- Combine or transfer ideas when compatibility allows.
- Keep failed replications visible.

This directly matches HIP-1401's existing Pareto and population machinery. The new work is decentralized ownership, discovery and replay.

Research can progress at three levels:

1. **Model and system evolution:** improve weights, memory, kernels, algorithms and architecture.
2. **Research-method evolution:** improve proposal strategies, experiment allocation and search efficiency.
3. **Coordination evolution:** compare bounded scheduling and migration policies across participating peers.

An experiment may propose a new evaluator or governance policy, but it cannot replace the evaluator or permissions currently judging that same experiment. New policies require separate validation and explicit adoption.

#### Search budget

No finite system can exhaust every possible optimization. The operational goal is open-ended coverage under bounded resources:

- Reserve resources for replication as well as novel proposals.
- Use cheap correctness and small-scale probes before expensive evaluation.
- Compare strategies under total cost, including failed trials, teacher inference, compilation, data preparation, validation and storage.
- Publish the objective tradeoff instead of ranking by number of runs or commits.
- Let participants choose exploration topics and limits; a global leaderboard should not be their only incentive.

Novelty search, MAP-Elites, Bayesian optimization, population search and LLM-assisted code mutation are candidate research strategies. Each can be evaluated and replaced using the same protocol.

### 7. How improvements combine

#### Compatible weight-space contributions

Define compatibility using exact base artifacts and forward semantics, not only tensor dimensions:

- Architecture, tensor names, shapes, ordering and expert indexing.
- Tokenizer, vocabulary and special-token semantics.
- Normalization, positional encoding, GDN/state layout and activation conventions.
- Quantization codes, scales, rotation bases and dequantization rules.
- Adapter scaling, target modules and inheritance.
- Trainable parameter set, objective and optimizer protocol for training cohorts.

For a low-rank adapter, the represented update is:

$$
\Delta W_i = (\alpha_i/r_i) B_i A_i.
$$

A candidate composition may test:

$$
W' = W_{\mathrm{base}} + \sum_i \lambda_i\Delta W_i + S.
$$

This is a proposal, not a guarantee. Averaging the A and B factors independently introduces different cross terms. Packed quantized codes cannot be averaged as if they were real-valued parameters.

Keep edits in a declared mathematical representation, or retain separately routable modules. Re-quantize only the relevant supported tensors when the tested recipe requires it. A stale-parent edit requires explicit rebasing and requalification.

TIES and DARE offer candidate-generation methods for compatible model deltas. Neither makes arbitrary updates safely composable. Their usefulness to Hanzo must be measured on the actual architecture, base, quantization and workloads.

References:

- https://arxiv.org/abs/2306.01708
- https://arxiv.org/abs/2311.03099

#### Heterogeneous models

Different architectures or tokenizers can exchange:

- Rights-cleared source knowledge and executable tasks.
- Verified solutions and tool-use patterns.
- Public teacher outputs for a declared distillation experiment.
- Algorithms, compiler techniques and evaluation methods.
- Separately routed experts or tools.

They should not be assumed to have a meaningful direct tensor average. Federated distillation is one research route, but classical small-scale demonstrations do not establish performance or privacy for current large hybrid MoE models.

Reference: https://arxiv.org/abs/1910.03581

#### Global benefit

An improvement can benefit the commons without appearing in every checkpoint. A more efficient Metal schedule helps Metal users; its scheduling idea may later transfer to CUDA. A new verified fact can improve a memory bank without weight training. A failed compression experiment can prevent others from wasting the same compute.

Maintain lineage and discoverability so these transfers preserve credit and conditions of validity.

### 8. Training is one optional method

Early experiments SHOULD emphasize, in this order:

1. Programmable memory and exact source retrieval.
2. Quantization, rotations, low-rank/sparse reconstruction and execution optimization.
3. Surgical compatible weight edits and model composition.
4. Targeted adapters or distillation when a clear experiment justifies learning parameters.
5. Full-model decentralized training only in explicitly opted-in compatible cohorts.

Broad RL is not required for this loop. Optional RL or other objective optimization must specify what is being improved, what data and tools are authorized, what budget applies, and what independent evaluation decides whether it helped.

#### Research to reuse

| Mechanism | Relevant contribution | Important limit |
|---|---|---|
| Hivemind / Moshpit-style averaging | DHT discovery and decentralized group parameter averaging without a permanent master | Temporary group coordination and protocol-compatible participants still exist |
| OpenDiLoCo | Open implementation of low-communication training using Hivemind | Common model/objective and outer optimization protocol are required |
| Factored Gossip DiLoCo, ICML 2026 | Mixing/gossip to reduce blocking communication and improve resilience | Reported experiments reach billion-parameter models; Hanzo's hybrid model needs separate qualification |
| DeMo | Transform-domain compression of optimizer communication | Reference implementation uses synchronous process-group collectives; compression alone is not leaderless participation |
| Decoupled DiLoCo, April 2026 | Asynchronous learners and straggler/failure handling | Explicit central synchronizer; cannot be presented as leaderless |
| Petals | Public-model distributed inference and fine-tuning across volunteer servers | Compute pooling does not itself govern shared model evolution or protect secrets from ordinary hosts |

Hivemind is MIT and OpenDiLoCo is Apache-2.0 in the inspected repositories. Check every imported implementation's exact revision and license; a paper describing an algorithm is not a blanket code license.

References:

- https://github.com/learning-at-home/hivemind
- https://learning-at-home.readthedocs.io/en/latest/modules/averaging.html
- https://github.com/PrimeIntellect-ai/OpenDiLoCo
- https://arxiv.org/abs/2606.22768
- https://github.com/bloc97/DeMo/blob/main/demo.py
- https://arxiv.org/abs/2604.21428
- https://github.com/bigscience-workshop/petals

### 9. Evidence, independent qualification and resistance to gaming

#### Evidence contract

Finalize one Engine verification receipt contract and retain existing Run/Evaluation/Claim objects. An external peer attestation references the receipt's exact bytes, schema and content hash. It does not modify the measurement record or create a third benchmark format.

Require:

- Actual loaded model/tokenizer/adapter identities, or explicit unverified status.
- Bound suite, prompts, graders, runtime revision, compiler and workload configuration.
- Measurement definitions and units; missing values remain missing.
- Complete per-item outcome accounting, including errors, cancellations and partial runs.
- Paired parent/candidate comparisons where applicable.
- Resources actually measured, with unmetered energy or costs left unknown.
- Signer identity, independent operator claims and retrievable public artifacts.

A signature authenticates a statement. It does not alone prove that a GPU ran the workload, that the signer is independent, or that the measured gain generalizes.

#### Replication policy

Publication can be permissionless. Stronger qualification needs a declared trust model:

- Distinct keys are not sufficient evidence of independent operators.
- Record affiliations, infrastructure overlap and conflicts.
- Obtain independent reproduction appropriate to the claim.
- Include unpredictable challenge workloads where that meaningfully checks a computation.
- Require correctness before speed and preserve workload scope.
- Do not turn a model's own judgment into the only correctness oracle.
- Keep challenge and retraction events active in future adoption decisions.

An initial three-peer demonstration is an engineering acceptance test, not a universal security threshold or proof against collusion. Permissionless global rewards require stronger, explicit Sybil and fault assumptions.

Reference: https://www.microsoft.com/en-us/research/publication/the-sybil-attack/

#### Neural MoE contributions

Under [HIP-1491](./hip-1491-zen8-neural-moe.md), session fast weights and HMEM entries stay local by default.
A contributor must explicitly authorize any export. The receiving evaluator
checks architecture, lineage, provenance and measured behavior before accepting
a candidate. A recursive improvement claim requires a comparison of learning
rules on identical fresh starting weights under equal compute.

#### Evaluation contamination

Keep development feedback separate from final qualification. Record how many candidates were tested and what feedback was exposed. Repeatedly tuning against a named holdout makes it part of the development process.

Use multiple independently administered suites, rotating sealed challenges, and public development cases. Raw sealed examples cannot be silently copied into training or memory banks. Privacy-preserving evaluation services may reveal aggregate evidence without distributing protected items.

Reference: https://proceedings.neurips.cc/paper/2015/hash/bad5f33780c42f2588878a9d07405083-Abstract.html

#### Poisoning and supply-chain behavior

All contributed code is untrusted until isolated and qualified. Signed malicious code is still malicious code. Sandboxes must enforce filesystem, syscall, egress, time, memory and accelerator limits; candidate code must not access production credentials, host model-private paths or evaluator secrets.

Validate weight edits for shape, bounds, nonfinite values, representation compatibility and behavioral regressions. Aggregation must not assume that training completion implies a beneficial update. Federated model poisoning and model-replacement attacks are demonstrated research concerns.

Reference: https://proceedings.mlr.press/v108/bagdasaryan20a.html

### 10. Privacy and public benefit

Use three explicit data scopes:

| Scope | Where it may run | What may be shared |
|---|---|---|
| Public research | Ordinary opted-in peers | Authorized public inputs, code, model artifacts and chosen results |
| Private federation | Explicitly trusted participants with scoped authorization | Only authorized aggregates, updates or reports under a stated privacy model |
| Personal/organizational local | Owner-controlled execution | Nothing by default; independently approved public derivations only |

Keeping raw data local is not, on its own, a privacy guarantee. Updates and gradients can reveal information. Secure aggregation hides individual contributions under its threat model; it does not prove that the aggregate is correct or eliminate all leakage. Differential privacy requires explicit clipping, noise, accounting, sampling and utility evaluation.

Ordinary volunteer-machine operators can inspect workloads, weights and inputs sent to their machines. A local sandbox protects the contributor's host; it does not make that host a confidential recipient. Any confidential-computing tier must be established for the exact supported hardware/software path with a verified attestation policy. Do not infer such support from a GPU family label.

Public distribution must include usable rights, source attribution and derivation lineage. Recording a run does not grant permission to train on its inputs or publish raw responses. Revoking future use cannot guarantee deletion of already distributed public copies.

References:

- https://proceedings.neurips.cc/paper/2019/hash/60a6c4002cc7b29142def8871531281a-Abstract.html
- https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/

### 11. Resource control and decentralized scheduling

Each hanzod research agent should:

- Enforce local CPU, RAM, VRAM/unified-memory, scratch, network, thermal/battery and wall-time limits.
- Reserve resources before work starts and retain the lease/accounting record through crash recovery.
- Distinguish willingness to publish results, share raw outputs, contribute idle compute, and train.
- Pause or preempt according to the owner's consent without interrupting unrelated workloads.
- Accept only supported typed work contracts or reviewed, isolated executable bundles.
- Restrict experiment side effects to the declared sandbox and artifact outputs.
- Keep private services and production model admission independent of public research enthusiasm.

Peer work intents can reduce accidental duplication without becoming a global exclusive lock. Intentional independent replication is valuable. An exclusive paid lease or network-wide funding ceiling requires explicit budget authority or settlement consensus; eventually consistent research gossip alone cannot prevent double spending.

During a partition, allow only locally reserved or safely escrowed resources. Do not treat network loss as permission to exceed a shared budget.

### 12. Governance and incentives

The commons needs governance over protocol versions and shared resources while preserving the ability to fork and independently adopt.

- Anyone may propose a protocol change.
- A proposed policy is itself an immutable artifact with an explicit migration and compatibility contract.
- Existing rules govern validation until a participant explicitly adopts the new rules.
- Research agents cannot change their own budget enforcement, evaluator, signing keys or deployment authority.
- Contributors retain attribution across derivatives; reviewers and independent reproducers receive credit.
- Reputation is scoped evidence of prior work, not proof of truth and not permission to operate someone else's infrastructure.

Hanzo Network can provide optional commitment anchoring, funded work settlement and protocol governance under its qualified live contracts. It should not be required for local experimentation or public evidence reproduction. No token issuance, rewards or governance entitlement is asserted by this HIP.

Reward policies should value independently reproduced useful work, valid counterevidence and maintained artifacts. Avoid paying solely for GPU-hours, model-generated praise, self-reported score increases or near-duplicate submissions. Exact marginal credit across interacting discoveries is difficult; use a transparent bounded program rather than claiming perfect causal attribution.

### 13. Implementation sequence and acceptance gates

#### Milestone 0 — One reliable evidence contract

Owner: Engine, CLI, App and research runtime.

Status: open. Reconcile the two receipt formats observed on `main` (section 2). Pin one producer fixture and generated/shared contract. Test exact schema IDs, number encoding, microsecond/millisecond conversions, missing fields, unsupported versions, partial runs, ungraded runs, real weight identities and signatures where present.

Acceptance: Engine, Rust CLI, TypeScript App and the backend agree on the same fixture and reject the same invalid variants. Native Factory qualifies the exact revisions. No change to model promotion policy follows automatically.

#### Milestone 1 — Portable public research bundles

Owner: HIP-1334 / HIP-1401 and their SDKs.

Export/import existing candidates, artifacts, runs, comparisons, evidence and counterevidence with content hashes, rights, lineage and resource declarations. Support offline bundle transfer and independently hosted mirrors.

Acceptance: a clean external machine can reproduce a public experiment without internal source trees, organization secrets or private model files.

#### Milestone 2 — Leaderless public exchange

Owner: node / Mesh / research runtime.

Add peer identity validation, multiple discovery paths, bounded artifact transfer, duplicate-tolerant event replication, local policy views and independent worker admission.

Acceptance: three independently operated peers continue to propose, run, replicate and adopt a public candidate after the Hanzo API and the initial bootstrap peer are unavailable. This tests service independence, not adversarial consensus security.

#### Milestone 3 — Evolving candidates and composition

Owner: ML, Engine, knowledge/memory and research.

Begin with canonical DSL kernel changes, quantization recipes, public memory improvements and compatible low-rank/sparse edits. Implement tested compatibility checks and explicit composition candidates.

Acceptance: at least one useful improvement is independently reproduced and adopted on a matching profile; a deliberately regressing composition is rejected; counterevidence changes the local recommendation without erasing history.

#### Milestone 4 — Optional federated learning cohorts

Owner: training runtime.

Run a small public compatible-base adapter or small-model experiment comparing local-only, centralized reference and peer-learning methods under matched compute. Test dropout, stale updates, optimizer restore, update compression and participant churn.

Acceptance: measured before/after quality, communication and total resource costs; no claim that aggregate training helped unless it actually did. Full Zen7 training is a later separately budgeted experiment.

#### Milestone 5 — Durable community operation

Owner: public operators and protocol governance.

Publish stable implementation contracts, independent verifier onboarding, public study catalog, opt-in workload policies, public data-availability commitments and channel policies. Qualify optional settlement separately.

Acceptance: sustained operation and independent recovery, demonstrated revocation, multiple independent maintainers, portable forks and evidence that one operator's outage does not stop the commons.

### 14. First concrete multi-peer experiment

Choose one public model and a single bounded optimization. A canonical DSL matvec or compression recipe is a suitable starting point; avoid requiring access to a private model patch.

- Peer A publishes the parent artifact, candidate source/recipe, build contract, test shapes, numerical tolerances and preregistered end-to-end objective.
- Peer B reproduces correctness and performance on matching hardware.
- Peer C reruns a disjoint workload slice and publishes either corroboration or a counterexample.
- The candidate and parent are compared on matched settings, including real dispatch, prompt/output length, warmup, repetitions, memory and quality.
- Disable the central API and the original discovery node; peers still exchange evidence and derive a local recommendation.
- Reconnect in different event orders, with duplicate messages, and verify the same result under the same policy and complete evidence.
- Publish an incompatible or regressing second patch; verify it is not automatically folded into the successful candidate.
- Revoke one worker's consent and verify new work stops locally.

The deliverables are a reusable public improvement or a useful negative result, its reproducible evidence, and a demonstrated peer lifecycle. A leaderboard screenshot is insufficient.

The [conformance plan](../assets/hip-1478/conformance-plan.json) enumerates 20 cases, including the failure cases above. Every case is `not_run`. The plan is not a test receipt.

### 15. Research priorities for broad participation

The public study catalog should cover:

1. Canonical ternary prefill and multi-token verification kernels.
2. Decode matvec dispatch and small-batch scheduling.
3. Native low-bit execution and hardware-specific lowering.
4. Mixed precision and sensitive-tensor preservation.
5. Hadamard/rotation placement and fusion.
6. Low-rank plus sparse edit compression.
7. KV-cache precision, paging and locality.
8. GDN state reuse, checkpointing and isolation.
9. Speculative decoding with measured accepted tokens per unit time.
10. Prefix, tool-result and public knowledge caching.
11. Memory-bank compilation and exact source retrieval.
12. Cross-language and code knowledge transfer.
13. Compatible edit/adapter composition.
14. Test-time compute and recurrent-depth policies.
15. Sparse attention with explicit quality qualification.
16. Heterogeneous-model distillation.
17. Federated optimizer compression and gossip.
18. Autonomous experiment design and search efficiency.
19. Independent evaluation, counterexamples and contamination controls.
20. Recovery, placement, data availability and energy-aware execution.

This catalog is open-ended. Anyone can introduce a new research direction through a declared mutation surface or propose a new surface through the existing registry process. Every direction has an experiment and evidence contract rather than an assumed gain.

### 16. Amendments to existing owners

This HIP does not duplicate its owners' records. It extends them. The two pointers below are carried in the owning HIPs by this change; the remainder are proposed to their owners as separate amendments.

Carried by this change:

- HIP-1475: a locally authorized public peer mode that does not require a live `api.hanzo.ai` request, separate from IAM-managed commercial resource enrollment.
- HIP-1403: multiple independent research controllers and evaluators, with qualified behavior when a central service disappears or peers partition.

Proposed to the owner:

- HIP-1401: public peer profile, independently selected population archives, explicit cohort compatibility, adoption-view semantics.
- HIP-1334: portable signed object replication and evidence imports; canonical identity and purpose rules preserved.
- HIP-1333: compatible-cohort peer learning, staleness, recovery and privacy accounting.
- HIP-1473: decentralized discovery and replication, independently operated artifact mirrors.
- HIP-1472: proof, attribution, authority and settlement stay separate; independent verifier evidence and optional settlement integration.
- Engine, CLI and App: finalize the existing measurement contract and use cross-language fixtures.
- Factory and CD: consume public evidence as input to Hanzo's own release gates; production authority is preserved.

## Rationale

- **Amend owners, not fork them.** A second candidate identity or receipt format would recreate the split in section 2. Federation is a profile over existing records.
- **Evidence converges; truth does not.** Event replication can make peers agree on evidence. Adoption stays a local, policy-bound decision, so partitions show disagreement instead of hiding it.
- **Composition is a new experiment.** Two individually successful changes interact; the combination needs its own evidence.
- **Training is optional.** Memory, kernels, compression, and surgical edits often deliver gains at far lower cost and risk than full-model training.

## Security Considerations

1. **Untrusted code.** Signed malicious code is still malicious. Contributed code runs only in isolation with filesystem, syscall, egress, time, memory and accelerator limits, and no production credentials (section 9).
2. **Sybil and collusion.** Distinct keys do not prove distinct operators. The three-peer demonstration tests service independence, not adversarial consensus. Permissionless global rewards require stronger explicit assumptions (section 9).
3. **Evaluation leakage.** Reused holdouts become training signal. Sealed items MUST NOT enter training or memory banks (section 9).
4. **Poisoning.** Weight edits and federated updates are validated for shape, bounds, non-finite values and behavioral regression before any composition (section 9).
5. **Privacy.** Local data is not private by virtue of staying local; updates leak. Ordinary volunteer hosts can read what they run. Confidential execution requires an attested, supported hardware path (section 10).
6. **Budget double spending.** Gossip cannot enforce a shared funding ceiling; partitioned peers use only locally reserved or escrowed resources (section 11).
7. **Authority creep.** Public discovery grants no rights over another operator's machines, and research agents cannot change their own budget enforcement, evaluator, signing keys or deployment authority (section 12).

## References

- [HIP-0512](./hip-0512-experiment-the-evidence-plane.md) — Experiment, the Evidence Plane
- [HIP-1333](./hip-1333-train-one-endpoint-for-training.md) — Train, One Endpoint for Training
- [HIP-1334](./hip-1334-research-unified-runtime.md) — Research Unified Runtime
- [HIP-1401](./hip-1401-evolutionary-candidate-and-population-protocol.md) — Evolutionary Candidate and Population Protocol
- [HIP-1403](./hip-1403-autonomous-scientific-research-protocol.md) — Autonomous Scientific Research Protocol
- [HIP-1472](./hip-1472-decentralized-intelligence-factory-and-poui.md) — Decentralized Intelligence Factory and PoUI
- [HIP-1473](./hip-1473-hanzo-mesh-collective-intelligence-civilization.md) — Hanzo Mesh
- [HIP-1475](./hip-1475-opt-in-compute-sharing.md) — Opt-In Compute Sharing
- Hivemind: https://github.com/learning-at-home/hivemind
- OpenDiLoCo: https://github.com/PrimeIntellect-ai/OpenDiLoCo
- DiLoCo: https://arxiv.org/abs/2311.08105
- Factored Gossip DiLoCo: https://arxiv.org/abs/2606.22768
- Decoupled DiLoCo: https://arxiv.org/abs/2604.21428
- DeMo: https://github.com/bloc97/DeMo
- Petals: https://github.com/bigscience-workshop/petals
- TIES: https://arxiv.org/abs/2306.01708
- DARE: https://arxiv.org/abs/2311.03099
- FedMD: https://arxiv.org/abs/1910.03581
- CRDTs: https://arxiv.org/abs/1805.06358
- The Sybil Attack: https://www.microsoft.com/en-us/research/publication/the-sybil-attack/
- Federated model poisoning: https://proceedings.mlr.press/v108/bagdasaryan20a.html
- Gradient leakage: https://proceedings.neurips.cc/paper/2019/hash/60a6c4002cc7b29142def8871531281a-Abstract.html
- Practical secure aggregation: https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/
- Adaptive holdout reuse: https://proceedings.neurips.cc/paper/2015/hash/bad5f33780c42f2588878a9d07405083-Abstract.html
- [Continuously-Learning Private AI](https://papers.hanzo.ai/pdfs/hanzo-continuous-learning-privacy.pdf) (2026-06-15, Hanzo Research Paper)

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
