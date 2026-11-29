import { describe, expect, it } from "vitest"
import { validateEvidenceCard } from "../evidence-schema"
import { makeCard } from "./fixtures"

describe("validateEvidenceCard", () => {
  it("accepts a complete demo L1 card", () => {
    const result = validateEvidenceCard(makeCard())
    expect(result.ok).toBe(true)
  })

  it.each(["excerpt", "source_url", "language", "published_on", "level", "sample_size"])(
    "rejects a card missing %s",
    (field) => {
      const raw: Record<string, unknown> = { ...makeCard() }
      delete raw[field]
      const result = validateEvidenceCard(raw)
      expect(result.ok).toBe(false)
      if (!result.ok) expect(result.invalid.errors.join(" ")).toContain(field)
    },
  )

  it.each([-1, 1.5, "30", true])("rejects invalid sample_size %s", (sampleSize) => {
    const result = validateEvidenceCard({ ...makeCard(), sample_size: sampleSize })
    expect(result.ok).toBe(false)
    if (!result.ok) expect(result.invalid.errors.join(" ")).toContain("sample_size")
  })

  it("rejects contract-external fields", () => {
    const result = validateEvidenceCard({ ...makeCard(), unexpected: true })
    expect(result.ok).toBe(false)
    if (!result.ok) expect(result.invalid.errors.join(" ")).toContain("契约外字段")
  })

  it("rejects impossible calendar dates", () => {
    const result = validateEvidenceCard(makeCard({ published_on: "2026-02-30" }))
    expect(result.ok).toBe(false)
    if (!result.ok) expect(result.invalid.errors.join(" ")).toContain("published_on")
  })

  it("requires review_id for real L1 cards", () => {
    const result = validateEvidenceCard(makeCard({ is_demo_data: false }))
    expect(result.ok).toBe(false)
    if (!result.ok) expect(result.invalid.errors.join(" ")).toContain("review_id")
  })

  it("rejects claim assignment on irrelevant cards", () => {
    const result = validateEvidenceCard(makeCard({ relevance: "irrelevant", claim_id: "capacity" }))
    expect(result.ok).toBe(false)
    if (!result.ok) expect(result.invalid.errors.join(" ")).toContain("不相关评论不得归属")
  })
})
