import { describe, expect, it } from "vitest"
import { decideFromVotes, normalizeEnvelope } from "../evidence-envelope"
import { makeCard, makeDecision } from "./fixtures"

describe("decideFromVotes", () => {
  it.each([
    [29, 0, "insufficient"],
    [30, 0, "supported"],
    [21, 9, "supported"],
    [20, 10, "conflicting"],
    [15, 15, "conflicting"],
    [0, 30, "refuted"],
    [0, 0, "insufficient"],
  ] as const)("maps %i support / %i oppose to %s", (support, oppose, expected) => {
    expect(decideFromVotes(support, oppose).state).toBe(expected)
  })

  it("keeps descriptive intervals below the sample gate", () => {
    const result = decideFromVotes(29, 0)
    expect(result.state).toBe("insufficient")
    expect(result.supportInterval?.n).toBe(29)
  })
})

describe("normalizeEnvelope", () => {
  it("isolates invalid cards without dropping valid cards", () => {
    const result = normalizeEnvelope(
      {
        scenario: "real",
        cards: [makeCard(), { ...makeCard(), sample_size: "30" }],
        l2_cards: [{ ...makeCard({ level: "L2" }), language: "" }],
        questions: ["下一步访谈谁？"],
      },
      "test",
    )

    expect(result.cards).toHaveLength(1)
    expect(result.invalidCards).toHaveLength(1)
    expect(result.l2Cards).toHaveLength(0)
    expect(result.l2InvalidCards).toHaveLength(1)
    expect(result.questions[0]?.source).toContain("待验证假设")
  })

  it("does not trust decisions when real and demo L1 are mixed", () => {
    const result = normalizeEnvelope(
      {
        scenario: "real",
        cards: [
          makeCard(),
          makeCard({ is_demo_data: false, review_id: "review-1", excerpt: "Real review." }),
        ],
        decision: makeDecision({ n_total: 2, n_l1: 2, n_polarized: 2 }),
        claim_decisions: [makeDecision({ n_total: 2, n_l1: 2, n_polarized: 2 })],
      },
      "test",
    )

    expect(result.decision).toBeNull()
    expect(result.claimDecisions).toEqual([])
  })

  it("rejects a decision summary that does not match the cards", () => {
    const result = normalizeEnvelope(
      {
        scenario: "real",
        cards: [makeCard()],
        decision: makeDecision({ n_total: 99, n_l1: 1, n_polarized: 1 }),
      },
      "test",
    )

    expect(result.decision).toBeNull()
  })

  it("rejects non-object envelopes", () => {
    expect(() => normalizeEnvelope([], "test")).toThrow("JSON 对象")
  })
})
