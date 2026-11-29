import { describe, expect, it } from "vitest"
import { groupCardsByHypothesis, HYPOTHESES, matchHypothesis } from "../hypotheses"
import { makeCard, makeDecision } from "./fixtures"

describe("matchHypothesis", () => {
  it("uses explicit claim_id before keywords", () => {
    expect(matchHypothesis(makeCard({ claim_id: "price", excerpt: "容量很大" }))?.id).toBe("price")
  })

  it("does not guess a different hypothesis for an unknown explicit claim_id", () => {
    expect(matchHypothesis(makeCard({ claim_id: "unknown", excerpt: "容量很大" }))).toBeNull()
  })

  it("falls back to keywords only when claim_id is missing", () => {
    expect(matchHypothesis(makeCard({ claim_id: null, excerpt: "容量很大" }))?.id).toBe("capacity")
  })
})

describe("groupCardsByHypothesis", () => {
  it("separates irrelevant and unassigned cards", () => {
    const result = groupCardsByHypothesis(
      [
        makeCard(),
        makeCard({ claim_id: null, relevance: "irrelevant", stance: "insufficient" }),
        makeCard({ claim_id: "unknown" }),
      ],
      HYPOTHESES,
    )

    expect(result.groups[0]?.support).toHaveLength(1)
    expect(result.irrelevant).toHaveLength(1)
    expect(result.unassigned).toHaveLength(1)
  })

  it("forces insufficient when the backend sample is below the gate", () => {
    const decision = makeDecision({
      state: "supported",
      gate_status: "pass",
      n_total: 29,
      n_l1: 29,
      n_polarized: 29,
    })
    const result = groupCardsByHypothesis([makeCard()], HYPOTHESES, [decision])

    expect(result.groups[0]?.status).toBe("insufficient")
    expect(result.groups[0]?.evidenceInsufficient).toBe(true)
  })

  it("uses the same n>=30 gate for fallback decisions", () => {
    const cards = Array.from({ length: 30 }, (_, index) =>
      makeCard({ excerpt: `Praktisch und geräumig. ${index}` }),
    )
    const result = groupCardsByHypothesis(cards, HYPOTHESES)

    expect(result.groups[0]?.status).toBe("supported")
    expect(result.groups[0]?.decision.n_polarized).toBe(30)
  })

  it("does not count non-canonical duplicates toward the gate", () => {
    const cards = Array.from({ length: 30 }, (_, index) =>
      makeCard({
        excerpt: `Praktisch und geräumig. ${index}`,
        dedup: index === 29
          ? { cluster_id: 0, dup_count: 2, is_canonical: false }
          : { cluster_id: index, dup_count: 1, is_canonical: true },
      }),
    )
    const result = groupCardsByHypothesis(cards, HYPOTHESES)

    expect(result.groups[0]?.decision.n_polarized).toBe(29)
    expect(result.groups[0]?.status).toBe("insufficient")
  })
})
