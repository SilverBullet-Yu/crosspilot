import { describe, expect, it } from "vitest"
import type { Hypothesis } from "../hypotheses"
import { buildValidationPlan } from "../validation-plan"
import { makeCard, makeDecision } from "./fixtures"

function buildPlan(hypothesis: Hypothesis, demo = true) {
  return buildValidationPlan({
    hypothesis,
    status: "insufficient",
    product: "旅行收纳包",
    decision: makeDecision({ n_total: 1, n_l1: 1, n_polarized: 1 }),
    support: demo ? [makeCard()] : [makeCard({ is_demo_data: false, review_id: "review-1" })],
    oppose: [],
  })
}

describe("buildValidationPlan", () => {
  it.each([
    ["capacity", "大容量 vs 轻便尺寸"],
    ["features", "多隔层 vs 开放空间"],
    ["price", "低价表达 vs 价值表达"],
  ] as const)("builds the %s domain plan", (id, prototypeTitle) => {
    const hypothesis: Hypothesis = {
      id,
      title: id,
      probe: "请找一个反例。",
      keywords: [],
    }
    const plan = buildPlan(hypothesis)

    expect(plan.prototypeTitle).toContain(prototypeTitle)
    expect(plan.copyVariants.map((variant) => variant.label)).toEqual(["A", "B"])
  })

  it("marks demo evidence and avoids market-effect claims", () => {
    const plan = buildPlan({ id: "custom", title: "自定义卖点", probe: "", keywords: [] })

    expect(plan.basis.mode).toBe("demo")
    expect(plan.notice).toContain("模拟示例")
    expect(plan.notice).toContain("不构成真实消费者证据或市场效果结论")
  })

  it("marks real evidence as a draft rather than a proven result", () => {
    const plan = buildPlan({ id: "custom", title: "自定义卖点", probe: "", keywords: [] }, false)

    expect(plan.basis.mode).toBe("real")
    expect(plan.notice).toContain("待测试草案")
    expect(plan.notice).toContain("不代表已测得市场效果")
  })

  it("includes sample-size and non-extrapolation safeguards", () => {
    const plan = buildPlan({ id: "custom", title: "自定义卖点", probe: "", keywords: [] })
    expect(plan.sampleCriteria.join(" ")).toContain("样本不足")
    expect(plan.sampleCriteria.join(" ")).toContain("外推为总体偏好")
  })
})
