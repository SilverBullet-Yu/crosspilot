import { describe, expect, it } from "vitest"
import { buildCasePackage } from "../case-export"
import { HYPOTHESES } from "../hypotheses"
import { buildValidationPlan } from "../validation-plan"
import { makeCard, makeDecision, makeEnvelope } from "./fixtures"

function hypothesisPlan() {
  const hypothesis = HYPOTHESES[0]!
  const decision = makeDecision({ n_total: 1, n_l1: 1, n_polarized: 1 })
  return {
    hypothesis,
    status: "insufficient" as const,
    statusNote: "证据不足",
    decision,
    plan: buildValidationPlan({
      hypothesis,
      status: "insufficient",
      product: "旅行收纳包",
      decision,
      support: [makeCard()],
      oppose: [],
    }),
  }
}

describe("buildCasePackage", () => {
  it("marks demo scenarios and forbids market-effect claims", () => {
    const result = buildCasePackage(
      makeEnvelope({ scenario: "demo_limited", cards: [makeCard()] }),
      [hypothesisPlan()],
      [],
      "2026-11-29T00:00:00Z",
    )

    expect(result.is_demo_data).toBe(true)
    expect(result.market_effect_claim_allowed).toBe(false)
    expect(result.disclaimer).toContain("模拟演示数据")
  })

  it("marks real evidence as non-random and non-extrapolatable", () => {
    const result = buildCasePackage(
      makeEnvelope({ cards: [makeCard({ is_demo_data: false, review_id: "review-1" })] }),
      [hypothesisPlan()],
      [],
      "2026-11-29T00:00:00Z",
    )

    expect(result.is_demo_data).toBe(false)
    expect(result.market_effect_claim_allowed).toBe(false)
    expect(result.disclaimer).toContain("非随机样本")
  })

  it("treats any demo card in a real scenario as demo data", () => {
    const result = buildCasePackage(
      makeEnvelope({ scenario: "real", cards: [makeCard()] }),
      [hypothesisPlan()],
      [],
      "2026-11-29T00:00:00Z",
    )

    expect(result.is_demo_data).toBe(true)
  })

  it("preserves invalid-card audit counts", () => {
    const result = buildCasePackage(
      makeEnvelope({
        invalidCards: [{ errors: ["bad card"], raw: {} }],
        l2InvalidCards: [{ errors: ["bad l2"], raw: {} }],
      }),
      [hypothesisPlan()],
      [],
      "2026-11-29T00:00:00Z",
    )

    expect(result.evidence.invalid_card_count).toBe(1)
    expect(result.evidence.invalid_card_errors).toEqual([["bad card"]])
    expect(result.evidence.l2_invalid_card_count).toBe(1)
    expect(result.evidence.l2_invalid_card_errors).toEqual([["bad l2"]])
  })
})
