---
hip: 1491
title: Gen RecursiveSI Repair and Recall
author: Hanzo AI
type: Standards Track
category: Core
status: Draft
created: 2026-12-18
requires: HIP-1105, HIP-1145, HIP-1476
---

# HIP-1491: Gen RecursiveSI Repair and Recall

## Abstract

RecursiveSI measures whether Gen can repair an expression, persist a verified rule and use it again after reopening project memory.

## Motivation

A passing patch can be memorized, leak between projects or fail on a boundary. Each failure needs its own control.

## Specification

1. Start with two empty temporary projects. Score the broken fixtures in the first. Require zero passes.
2. Search the same arithmetic grammar for every task, up to three binary operators. The search receives development examples only.
3. Challenge each candidate on additional boundaries. Record rejected candidates. Repeat search with counterexamples before writing any fact.
4. Accept only a verified rule into project memory. A raw tool output MUST fail promotion. Reopen the store for scoring.
5. Measure batching, paging and ring indexing first. Add capacity, padding and retries. Preserve all first-round passes. The untouched project MUST stay at zero.
6. Grade with the restricted AST interpreter. Never execute candidate code. A live model comparison requires independent study IDs, pinned models, input splits and matched budgets.

**Evidence record.** The following nine fields MUST accompany a claim. Unavailable measurements
MUST be marked unknown. A missing required check blocks promotion.

`schema`, `suiteSha256`, `mechanism`, `cold`, `rounds`, `rejected`, `otherProject`, `rawWriteBlocked`, `liveModelEvaluated`.

Run `cargo run --locked --bin gen -- harness rsi --json` in `hanzoai/gen` at `56b6928` with Python 3 on Unix.
The [offline receipt](../docs/public/recursive-si-v1.json) records 0/6, 3/6 and 6/6, with zero
weight updates. The first page-index rule failed a boundary test. The replacement was
`(x-1)//y`. This measures project recall on known task IDs. Transfer, global memory,
PLE, HMEM and Zen 7 quality remain unmeasured. The evaluation suite is public and
was used during development. Keep confirmatory tasks separate.
