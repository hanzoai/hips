#!/usr/bin/env python3
"""Project the HIP corpus into a deterministic reconciliation inventory.

The inventory separates mechanical findings from content judgments. Heading
presence is a review candidate, not proof of conformance; runtime declarations are
recorded labels, not independently reproduced tests.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from index import front_matter, numbers_in

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "hip-reconciliation.json"
GENERATOR_VERSION = "1.0.0"

REVIEW_AREAS = (
    "architecture",
    "terminology",
    "motivation",
    "scope",
    "ownership",
    "dependencies",
    "interfaces",
    "semantics",
    "state",
    "events",
    "identity",
    "permissions",
    "security",
    "privacy",
    "reliability",
    "performance",
    "economics",
    "compatibility",
    "testing",
    "implementation",
    "documentation",
    "editorial",
    "licensing",
    "governance",
)
HEADING_WORDS = {
    "motivation": ("motivation", "rationale", "why"),
    "scope": ("scope", "non-goal", "non-responsibilit", "out of scope"),
    "ownership": ("ownership", "owner", "repository", "implementation ownership"),
    "interfaces": ("interface", "api", "protocol", "wire", "address"),
    "semantics": ("semantic", "behavior", "behaviour"),
    "state": ("state", "storage", "record", "data model"),
    "events": ("event", "lifecycle"),
    "identity": ("identity", "principal", "tenant"),
    "permissions": ("permission", "authorization", "access control"),
    "security": ("security", "threat", "trust boundary"),
    "privacy": ("privacy", "data handling", "retention"),
    "reliability": ("reliability", "failure", "retry", "recovery"),
    "performance": ("performance", "benchmark", "latency", "throughput"),
    "economics": ("economic", "billing", "metering", "cost"),
    "compatibility": ("compatibility", "migration", "versioning"),
    "testing": ("testing", "test", "conformance", "acceptance"),
    "implementation": ("implementation", "runtime", "deployment"),
    "documentation": ("documentation", "tutorial", "guide"),
    "editorial": ("editorial", "article", "publication"),
    "licensing": ("licensing", "license"),
    "governance": ("governance", "approval", "change management"),
}
CATEGORY_LAYER = {
    "Core": "hanzo",
    "Meta": "hanzo",
    "Governance": "hanzo",
    "Application": "application-environment",
    "Interface": "application-environment",
    "Security": "economic-production",
    "Cryptography": "coordination",
    "Infrastructure": "execution",
    "Platform": "execution",
    "Operator": "execution",
    "Bridge": "coordination",
}
# Domain-specific layer assignments for Interface HIPs whose canonical HIP-0000
# responsibility sits outside the default application-environment surface.
INTERFACE_DOMAIN_LAYERS = {
    # Intelligence: model gateway, computer control, grounded answers, prompts, skills
    "0004": ["intelligence"],
    "0015": ["intelligence"],
    "0044": ["intelligence"],
    "1102": ["intelligence"],
    "1142": ["intelligence"],
    "1322": ["intelligence"],
    # Knowledge: search, cross-org catalog discovery, taxonomy
    "1112": ["knowledge"],
    "1147": ["knowledge"],
    "1155": ["knowledge"],
    # Coordination: chain registry, JSON-RPC, native balances
    "1020": ["coordination"],
    "1021": ["coordination"],
    "1022": ["coordination"],
    # Execution: workflows, triggers, messaging, transports, connectors, API contract, templates
    "0061": ["execution"],
    "0063": ["execution"],
    "0126": ["execution"],
    "1030": ["execution"],
    "1032": ["execution"],
    "1063": ["execution"],
    "1064": ["execution"],
    "1066": ["execution"],
    "1067": ["execution"],
    "1069": ["execution"],
    "1156": ["execution"],
    # Hanzo OS: unified settings, appearance, avatar, preferences, workspace blueprint
    "0529": ["hanzo-os"],
    "1040": ["hanzo-os"],
    "1042": ["hanzo-os"],
    "1141": ["hanzo-os"],
    "1471": ["hanzo-os"],
    # Economic production: compliance/AML, commerce/CRM/marketing/legal/captable/esign/experiments
    "0518": ["economic-production"],
    "1106": ["economic-production"],
    "1110": ["economic-production"],
    "1111": ["economic-production"],
    "1115": ["economic-production"],
    "1116": ["economic-production"],
    "1120": ["economic-production"],
    "1121": ["economic-production"],
    "1125": ["economic-production"],
    "1131": ["economic-production"],
    "1135": ["economic-production"],
    "1136": ["economic-production"],
    "1137": ["economic-production"],
    "1143": ["economic-production"],
    "1150": ["economic-production"],
    "1153": ["economic-production"],
    "1311": ["economic-production"],
}
LEGACY_TERMS = {
    "Hanzo Jobs": "tasks",
    "Hanzo Auto": "flow",
    "Hanzo Assets": "library",
    "Hanzo Scheduler": "flow",
    "Hanzo POS": "commerce",
    "Hanzo Campaigns": "marketing",
    "Hanzo Recruit": "hr",
    "Hanzo Sales": "crm",
    "Hanzo Sign": "esign",
}
MATERIAL_DISCREPANCIES = [
    {
        "id": "tokenomics-supply-conflict",
        "severity": "P0",
        "owner": "Law",
        "title": "Reconcile HIP-0001 2T supply with LP-5220 / HIP-1472 1B subsidy before any settlement claim.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "HIPs/hip-0001-ai-coin-hanzos-native-currency.md",
            "HIPs/hip-1472-decentralized-intelligence-factory-and-poui.md",
            "HIPs/hip-1418-hanzo-ai-application-catalog.md",
        ],
    },
    {
        "id": "public-private-repository-ownership",
        "severity": "P0",
        "owner": "Dev",
        "title": "Separate implementation repositories from public source and specification projections.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "capabilities.json",
            "standard.json",
            "HIPs/hip-0135-what-is-public.md",
        ],
    },
    {
        "id": "cyber-owning-hip-missing",
        "severity": "P0",
        "owner": "Dev",
        "title": "Designate a Cyber owning HIP or declare Cyber explicitly as a capability composition.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "capabilities.json",
            "HIPs/hip-1418-hanzo-ai-application-catalog.md",
        ],
    },
    {
        "id": "ontology-owner-missing",
        "severity": "P0",
        "owner": "Dev",
        "title": "Define an ontology owner and contract or remove ontology-engine implications from the architecture.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "HIPs/hip-0522-the-context-graph.md",
            "HIPs/hip-1198-graph-assertion-plane.md",
        ],
    },
    {
        "id": "tasks-library-ownership-collisions",
        "severity": "P0",
        "owner": "Dev",
        "title": "Resolve the product-overlay collisions between Jobs/Tasks and Assets/Library without merging distinct backend contracts silently.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "app-catalog.json",
            "capabilities.json",
            "HIPs/hip-1062-tasks-the-durable-run.md",
            "HIPs/hip-1160-todo-work-item-board.md",
            "HIPs/hip-1429-hanzo-reader.md",
        ],
    },
    {
        "id": "app-capability-id-normalization",
        "severity": "P1",
        "owner": "Dev",
        "title": "Normalize application backend candidates to canonical capability IDs and resolve unregistered erp/plugin candidates.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["app-catalog.json", "capabilities.json"],
    },
    {
        "id": "research-agent-ownership",
        "severity": "P1",
        "owner": "Dev",
        "title": "Publish component-level ownership for research records, training, decisions, agent SDK, harness, and served agent store.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "HIPs/hip-1210-agents-define-run-keep.md",
            "HIPs/hip-1334-research-unified-runtime.md",
            "capabilities.json",
        ],
    },
    {
        "id": "enso-routing-ownership",
        "severity": "P1",
        "owner": "Dev",
        "title": "Encode Enso policy, router, family-data, and deployed-catalog ownership separately.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["HIPs/hip-0510-enso-learned-router.md", "standard.json"],
    },
    {
        "id": "runtime-audit-document-stale",
        "severity": "P1",
        "owner": "Doc",
        "title": "Refresh or remove the stale runtime audit counts and missing TSV reference.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["docs/audit/implementation-runtimes.md"],
    },
    {
        "id": "capability-snapshot-drift",
        "severity": "P1",
        "owner": "Dev",
        "title": "Regenerate capability and coverage projections against one pinned OpenAPI taxonomy.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["capabilities.json", "capability-coverage.txt"],
    },
    {
        "id": "repository-guide-drift",
        "severity": "P2",
        "owner": "Doc",
        "title": "Reconcile repository README and LLM guides against current entrypoints and manifests.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["HIPs/hip-0045-documentation-framework-standard.md"],
    },
    {
        "id": "unnumbered-research-drafts",
        "severity": "P2",
        "owner": "Doc",
        "title": "Assign HIP numbers to normative TeX drafts or mark them explicitly non-normative.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "hip-compute-settlement.tex",
            "hip-confidential-tier.tex",
            "hip-measured-boot.tex",
            "hip-node-identity-wallet.tex",
        ],
    },
    {
        "id": "content-distribution-edge-doc-drift",
        "severity": "P1",
        "owner": "Dev",
        "title": "Reconcile content documentation that says queued/published fan out with lifecycle.go, which fans out only on published.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["HIPs/hip-1116-content.md"],
    },
    {
        "id": "ecosystem-status-export-missing",
        "severity": "P1",
        "owner": "Dev",
        "title": "Implement the HIP-1474 ecosystem-status.json projection and probe receipts before using product-status claims.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": [
            "HIPs/hip-1474-canonical-ecosystem-architecture-product-status-map.md"
        ],
    },
    {
        "id": "corpus-applicability-review",
        "severity": "P1",
        "owner": "Doc",
        "title": "Complete applicability-aware content review for every HIP; mechanical heading candidates are not blanket defects.",
        "status": "todo",
        "task_plane": "tasks",
        "evidence": ["hip-reconciliation.json"],
    },
]


def prose(body: str) -> str:
    lines = []
    fence = ""
    for line in body.splitlines():
        marker = line.lstrip()[:3]
        if marker in {"```", "~~~"}:
            fence = "" if fence else marker
            continue
        if not fence:
            lines.append(line)
    return "\n".join(lines)


def section_candidates(body: str, meta: dict[str, str]) -> dict[str, bool]:
    text = prose(body)
    headings = "\n".join(re.findall(r"^#{1,6}\s+(.+)$", text, flags=re.M)).lower()
    result = {area: False for area in REVIEW_AREAS}
    result["architecture"] = bool(meta.get("architecture-layer")) or any(
        word in headings
        for word in ("architecture", "mental model", "system architecture")
    )
    result["terminology"] = "terminolog" in headings or "vocabulary" in headings
    result["dependencies"] = "dependenc" in headings or "prerequisite" in headings
    for area, words in HEADING_WORDS.items():
        if area in {"architecture", "terminology", "dependencies"}:
            continue
        result[area] = any(word in headings for word in words)
    if any(meta.get(f"implementation-{runtime}") for runtime in ("go", "cpp", "rust")):
        result["implementation"] = True
    return result


def layer_assignment(
    meta: dict[str, str], standard: dict
) -> tuple[list[str], str, str]:
    explicit = meta.get("architecture-layer")
    if explicit:
        return (
            [part.strip() for part in explicit.split(",") if part.strip()],
            "explicit",
            "high",
        )
    anchors: dict[str, list[str]] = {}
    for layer in standard["architecture"]["layers"]:
        for hip in layer["hips"]:
            anchors.setdefault(hip, []).append(layer["id"])
    hip = str(meta.get("hip", "")).zfill(4)
    if hip in anchors:
        return anchors[hip], "master-anchor", "high"
    if hip in INTERFACE_DOMAIN_LAYERS:
        return list(INTERFACE_DOMAIN_LAYERS[hip]), "domain-mapping", "medium"
    layer = CATEGORY_LAYER.get(meta.get("category", ""))
    if layer:
        return [layer], "category-inference", "low"
    return [], "unassigned", "none"


def dependency_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    low: dict[str, int] = {}
    components: list[list[str]] = []

    def visit(node: str) -> None:
        nonlocal index
        indices[node] = low[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)
        for target in sorted(graph[node]):
            if target not in indices:
                visit(target)
                low[node] = min(low[node], low[target])
            elif target in on_stack:
                low[node] = min(low[node], indices[target])
        if low[node] == indices[node]:
            component = []
            while True:
                item = stack.pop()
                on_stack.remove(item)
                component.append(item)
                if item == node:
                    break
            if len(component) > 1:
                components.append(sorted(component))

    for node in sorted(graph):
        if node not in indices:
            visit(node)
    return sorted(components, key=lambda component: component[0])


def terminology_candidates(title: str, body: str, hip: str) -> list[dict[str, str]]:
    text = prose(body)
    records = []
    for term, canonical in LEGACY_TERMS.items():
        if term not in text and term not in title:
            continue
        if hip == "1418":
            classification = "catalog-compatibility"
        elif term in title:
            classification = "owning-title"
        elif term in {"Hanzo Jobs", "Hanzo Assets"}:
            classification = "ownership-conflict"
        else:
            classification = "stale-prose-candidate"
        records.append(
            {"term": term, "canonical": canonical, "classification": classification}
        )
    return records


def build(root: Path = ROOT) -> dict:
    standard = json.loads((root / "standard.json").read_text(encoding="utf-8"))
    spent = {
        int(key)
        for key in json.loads((root / "spent.json").read_text(encoding="utf-8"))
    }
    paths = sorted((root / "HIPs").glob("hip-*.md"))
    parsed = []
    digest = hashlib.sha256()
    for path in paths:
        raw = path.read_bytes()
        digest.update(path.name.encode())
        digest.update(b"\0")
        digest.update(raw)
        meta, body = front_matter(raw.decode("utf-8"))
        parsed.append((path, meta, body))
    active = {str(meta.get("hip", "")).zfill(4) for _, meta, _ in parsed}
    graph = {
        str(meta.get("hip", "")).zfill(4): {
            f"{number:04d}" for number in numbers_in(meta.get("requires", ""))
        }
        for _, meta, _ in parsed
    }
    cycles = dependency_cycles(graph)
    cycle_by_hip = {
        hip: f"cycle-{index:02d}"
        for index, cycle in enumerate(cycles, start=1)
        for hip in cycle
    }

    records = []
    dangling_occurrences = Counter()
    for path, meta, body in parsed:
        hip = str(meta.get("hip", "")).zfill(4)
        text = prose(body)
        referenced = [
            f"{int(number):04d}" for number in re.findall(r"HIP-(\d{4})", text)
        ]
        dangling = sorted(
            {
                number
                for number in referenced
                if number not in active and number not in spent
            }
        )
        dangling_occurrences.update(
            number
            for number in referenced
            if number not in active and number not in spent
        )
        candidates = section_candidates(body, meta)
        layers, assignment, confidence = layer_assignment(meta, standard)
        terms = terminology_candidates(meta.get("title", ""), body, hip)
        issues = []
        if dangling:
            issues.append(
                {
                    "id": f"hip-{hip}-dangling-references",
                    "title": "Resolve textual references to nonexistent HIP IDs.",
                    "status": "todo",
                    "owner": "Doc",
                    "task_plane": "tasks",
                    "references": [f"HIP-{number}" for number in dangling],
                }
            )
        if hip in cycle_by_hip:
            issues.append(
                {
                    "id": f"hip-{hip}-dependency-cycle",
                    "title": "Review dependency cycle semantics and ordering.",
                    "status": "todo",
                    "owner": "Doc",
                    "task_plane": "tasks",
                    "cycle_id": cycle_by_hip[hip],
                }
            )
        if any(term["classification"] == "ownership-conflict" for term in terms):
            issues.append(
                {
                    "id": f"hip-{hip}-ownership-conflict",
                    "title": "Resolve legacy product terminology against backend ownership.",
                    "status": "todo",
                    "owner": "Dev",
                    "task_plane": "tasks",
                }
            )
        records.append(
            {
                "hip": f"HIP-{hip}",
                "file": f"HIPs/{path.name}",
                "title": meta.get("title"),
                "status": meta.get("status"),
                "type": meta.get("type"),
                "category": meta.get("category"),
                "architecture_layers": layers,
                "architecture_assignment": assignment,
                "architecture_confidence": confidence,
                "implementation": {
                    runtime: meta.get(f"implementation-{runtime}", "unassessed")
                    for runtime in ("go", "cpp", "rust")
                },
                "dependencies": [
                    f"HIP-{number:04d}"
                    for number in numbers_in(meta.get("requires", ""))
                ],
                "dependency_cycle": cycle_by_hip.get(hip),
                "dangling_references": [f"HIP-{number}" for number in dangling],
                "review": {
                    "status": "unassessed",
                    "applicability": "unassessed",
                    "section_candidates": candidates,
                    "missing_section_candidates": [
                        area for area, present in candidates.items() if not present
                    ],
                    "terminology_candidates": terms,
                    "issues": issues,
                },
            }
        )
    summary = {
        "hip_count": len(records),
        "status": dict(sorted(Counter(r["status"] for r in records).items())),
        "type": dict(sorted(Counter(r["type"] for r in records).items())),
        "category": dict(
            sorted(Counter(r["category"] or "unassigned" for r in records).items())
        ),
        "architecture_assignment": dict(
            sorted(Counter(r["architecture_assignment"] for r in records).items())
        ),
        "architecture_layers": dict(
            sorted(
                Counter(
                    layer for r in records for layer in r["architecture_layers"]
                ).items()
            )
        ),
        "implementation": {
            runtime: dict(
                sorted(Counter(r["implementation"][runtime] for r in records).items())
            )
            for runtime in ("go", "cpp", "rust")
        },
        "outstanding_review_hips": sum(
            r["review"]["status"] == "unassessed" for r in records
        ),
        "targeted_review_issues": sum(len(r["review"]["issues"]) for r in records),
        "material_discrepancy_count": len(MATERIAL_DISCREPANCIES),
        "dangling_reference_ids": len(dangling_occurrences),
        "dangling_reference_occurrences": sum(dangling_occurrences.values()),
        "dependency_cycle_count": len(cycles),
        "dependency_cycle_hips": sum(len(cycle) for cycle in cycles),
        "legacy_term_candidate_hips": sum(
            bool(r["review"]["terminology_candidates"]) for r in records
        ),
    }
    return {
        "schema_version": "1.0.0",
        "generator_version": GENERATOR_VERSION,
        "source": {
            "path": "HIPs/",
            "receipt": "corpus-content-digest",
            "digest": f"sha256:{digest.hexdigest()}",
            "heading_rules": "ATX headings outside fenced code; alias-aware candidate matching; no content-conformance inference.",
        },
        "master_architecture_hip": "HIP-0000",
        "review_scope": "Mechanical inventory only; section presence is not content conformance and runtime declarations are not independently reproduced tests.",
        "summary": summary,
        "mechanical_findings": {
            "dangling_references": {
                f"HIP-{number}": count
                for number, count in sorted(dangling_occurrences.items())
            },
            "dependency_cycles": [
                {"id": f"cycle-{index:02d}", "hips": cycle}
                for index, cycle in enumerate(cycles, start=1)
            ],
        },
        "material_discrepancies": MATERIAL_DISCREPANCIES,
        "hips": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    document = build(args.root)
    output = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if (
            not args.output.exists()
            or args.output.read_text(encoding="utf-8") != output
        ):
            print(f"HIP reconciliation drifted: {args.output}", file=sys.stderr)
            return 1
        return 0
    args.output.write_text(output, encoding="utf-8")
    print(f"wrote {args.output} ({len(document['hips'])} HIPs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
