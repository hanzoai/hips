---
hip: "0520"
title: Serving Topology — Three Tiers, Horizontally Scalable, Pinned Per Entity
author: Hanzo AI Team
type: Standards Track
category: Infrastructure
status: Final
implementation-go: partial
created: 2026-07-29
requires: HIP-0519
---


# HIP-0520: Serving Topology — Three Tiers, Horizontally Scalable, Pinned Per Entity

## Abstract

Three tiers, each holding one concern, each horizontally scalable:

```
  Edge / Tunnel ──▶ ingress  TLS termination, L4/L7 networking, and consensus-backed failover.
                ──▶ gateway  THE EDGE: stateless API trust boundary (JWT verify, authz, rate limit).
                ──▶ cloud    Application runtime: serves ANY request through embedded/lazy plugins (IAM, KMS, Commerce, DNS, Skills).
                      └── ZAP over UDS ──▶ plugins (lazy, capabilities)
```

One transport family: ZAP over QUIC between tiers, ZAP over a unix socket
on-host. Every tier scales by adding replicas.

Cloud is **stateless but pinned**: a replica owns no durable state, yet requests
for one entity land on one replica, because a per-org store has exactly one
writer.

## Specification

### The tiers

**Ingress** (`hanzoai/ingress`) terminates TLS, routes L4/L7 traffic, and pins stateful connections to the authorized writer published by Hanzo HA (`hanzoai/ha`, backed by `factory.hanzo.ai/luxdao/consensus/protocol/quasar`, HIP-0125). It holds no identity, mints no header,
makes no authorization decision. Any replica serves any request.

**Gateway** is the edge (HIP-0519): it strips client-supplied identity, verifies
the credential against IAM, mints the identity headers, and applies the rate
limit. Any replica serves any request, because the JWKS is cacheable and the
decision is a pure function of the token.

**Cloud** serves any request through the plugin framework. It holds no state of
its own; the state belongs to the plugins' stores, and a store has ONE OWNER.

### Pinned per entity

A per-org store has one writer, so two replicas must never open one org's store.
The request therefore goes to the replica that owns the entity:

```
  candidate = ha.Owner(entity, eligible replicas)   // HRW placement preference only
  writer    = quasar.Owner(entity)                  // fenced writer ownership
```

Rendezvous (HRW) hashing in `hanzoai/ha` proposes placement preferences only; Quasar/Kine coordination provides the authoritative fenced ownership epoch. Highest-Random-Weight hashing, not modulo: adding or removing a
replica moves only the keys that must move, rather than reshuffling every key.

The entity is the **owner of the store being written** — the org for per-org
data, the user or writer where the store is finer. It is read from the identity
the edge already minted, so pinning cannot disagree with tenancy; the route uses a watched, valid ownership record. A hash or cached route alone never authorizes a write.

**Pinning is a ROUTING property, never an authorization one.** A request that
reaches the wrong replica must be forwarded or refused, never served from a
store the replica does not own. Reading a store you were not routed to is the
single-writer violation this exists to prevent.

### Lazy plugins

A plugin's process starts on FIRST USE, not at boot. A host composing dozens of
plugins pays for the ones traffic reaches, not for the set. Dependency is a
typed capability the plugin declares and is handed: the call boots the callee if
it is registered, and the type — not a name string — is what says the dependency
exists (HIP-0519 §capabilities).

Laziness is what makes many plugins affordable, and it is why a replica can
serve ANY request: it need not hold every plugin resident to be able to answer
for any of them.

### Transport by locality, never by caller choice

The address SHAPE picks the transport, and one rule serves the listener and the
dialer alike, so a node can never bind one transport and be dialled on another:

| locality | address | transport |
|---|---|---|
| same process | — | no transport at all; call the consumer directly |
| same machine | a socket PATH (`/run/hanzo/x.sock`) | UDS — no kernel network stack, no port, no TLS to misconfigure |
| remote host | `host:port` | QUIC |

A cross-machine hop on plain TCP is the case worth naming: an agent shipping
every pod's telemetry across the cluster network carries other services' bodies,
which is exactly the traffic that must not be readable in transit.

Internal cross-machine links run Pure-PQ mTLS 1.3 (**`ML-KEM-1024` + `ML-DSA-65/87`**
on unified ZAP `:9999`, per [HIP-1510](./hip-1510-three-tier-pure-pq-internal-network-pki-and-spiffe-mtls.md)
and [HIP-1528](./hip-1528-canonical-naming-data-topology-and-unified-pq-zap-transport.md);
hybrid classical+PQ suites are rejected internally), so the session key is
strictly post-quantum with no per-caller crypto configuration. That
is the whole reason locality picks the transport rather than a flag: the secure
choice is the default one, and a caller cannot opt out by forgetting.

**A PQ transport needs an identity, and an identity is a KMS concern.** QUIC
cannot start without server credentials, so "enable QUIC" is not a config flag —
it is a key. Naming it in config and sourcing it anywhere but KMS is how a
transport silently falls back to unencrypted or fails at start for a reason the
operator cannot see.

### KMS is the only source of identity and environment

Every credential and every piece of environment comes from KMS: the transport's
TLS identity, a plugin's scoped material, a service's tokens. Never a plaintext
file, never a baked image layer, never an env var an operator pasted.

This is what makes a lazily-started plugin safe to start: the host injects that
child's own material, scoped to it, so a plugin holds exactly the secrets it was
issued and no sibling's. A shared secret handed to every child proves nothing
about any of them.

### Deployment

Every change deploys natively through **cd.hanzo.ai**. No hand-applied
manifests: a resource applied by hand is one git and the cluster can disagree
about, with nothing to detect the drift. HIP-0519 records two network policies
that are inert for exactly that reason.

`hanzoai/ingress` is the sole canonical L4/L7 networking and consensus-backed failover plane; both legacy standalone `hanzo-ha-proxy` and the transitional embedded Rust HA proxy in `hanzod` are retired. Ingress owns protocol-aware routing, multi-endpoint Kine lease observation, monotonic epoch fencing, and service-specific policies (fenced writers for SQL RW and KV, qualified replica pools for SQL RO, distributed storage pools for S3, and health/capacity-aware pools for Enso, Kai, and Zen). Gateway remains the stateless identity boundary and Cloud owns plugin routes. Follow HIP-0125 for fencing, coordination-client semantics, and promotion.

## Security Considerations

**A pin is not a permission.** Routing decides which replica answers;
authorization decides whether the answer is owed. A replica must apply the same
tenancy check whether or not it was the pinned one.

**The edge must be unavoidable.** Cloud replicas reachable without traversing
the gateway accept whatever headers a caller sends — see HIP-0519, where a
forged identity reads another tenant's secret.

## References

- HIP-0519 — One Identity Boundary (the edge, the header set, capabilities)
- HIP-0106 — Wire protocol stack
- Engineering Report — [Hanzo Vertical Agentic Cloud](https://papers.hanzo.ai/pdfs/hanzo-vertical-agentic-cloud.pdf) (2026-12-19, Hanzo Research Paper)
- Paper I — [Vertical Composition for Agentic Cloud Systems](https://papers.hanzo.ai/pdfs/vertical-composition.pdf) (2026-12-20, Hanzo Research Paper)
- [Cloud Economics of a Sovereign OSS Stack](https://papers.hanzo.ai/pdfs/hanzo-cloud-economics.pdf) (2026-06-15, Hanzo Research Paper)

## Copyright

Released under the MIT License.
