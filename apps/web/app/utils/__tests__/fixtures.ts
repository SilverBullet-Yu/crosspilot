import type { EvidenceEnvelope, ClaimDecisionSummary } from "../evidence-envelope"
import type { ValidEvidenceCard } from "../evidence-schema"

export function makeCard(overrides: Partial<ValidEvidenceCard> = {}): ValidEvidenceCard {
  return {
    excerpt: "Die Packwürfel sind sehr praktisch.",
    source_url: "https://example.com/reviews/1",
    language: "de",
    published_on: "2026-11-01",
    level: "L1",
    sample_size: 1,
    stance: "support",
    is_demo_data: true,
    claim_id: "capacity",
    market: "de",
    source_id: "demo-source",
    authorization: "演示数据",
    authorization_ref: "demo-1",
    ...overrides,
  }
}

export function makeDecision(
  overrides: Partial<ClaimDecisionSummary> = {},
): ClaimDecisionSummary {
  return {
    claim_id: "capacity",
    state: "insufficient",
    gate_status: "no_l1",
    support_interval: null,
    oppose_interval: null,
    n_total: 0,
    n_l1: 0,
    n_polarized: 0,
    n_insufficient: 0,
    dedup_clusters: 0,
    dedup_duplicated: 0,
    power_note: "没有 L1 证据。",
    inference_note: "当前样本不可外推总体。",
    ...overrides,
  }
}

export function makeEnvelope(overrides: Partial<EvidenceEnvelope> = {}): EvidenceEnvelope {
  return {
    query: "旅行收纳包",
    market: "de",
    data_mode: "snapshot",
    scenario: "real",
    stance: "insufficient",
    cards: [],
    invalidCards: [],
    questions: [],
    comparisons: [],
    generated_at: "2026-11-29T00:00:00Z",
    decision: null,
    claimDecisions: [],
    l1Notice: null,
    l1AuthorizationScope: [],
    l1SnapshotSha256: null,
    l2Cards: [],
    l2InvalidCards: [],
    l2Notice: null,
    dataSource: "test",
    ...overrides,
  }
}
