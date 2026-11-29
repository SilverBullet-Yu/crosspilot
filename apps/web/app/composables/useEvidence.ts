/**
 * 证据数据加载：fixtures / 真实 API 双模式。
 *
 * 后端契约（执行者A，字段名不得偏离）：
 *   GET /api/evidence?query=<关键词>       → 真实快照场景（scenario="real"）
 *   GET /api/evidence/demo?scenario=conflict|limited → 演示场景
 * 包络：{ query, market, data_mode, scenario, stance, cards, questions, generated_at,
 *         decision, claim_decisions, l1_notice?, l2_cards?, l2_notice? }
 * claim_decisions 按 claim_id 独立判定；questions 为 {text, source}[]；
 * l2_* 是知乎侧 L2 中文证据卡（demo 也返回全部模拟的 L2 卡）。
 *
 * NUXT_PUBLIC_API_BASE 环境变量切换数据源（nuxt.config.ts 注入 runtimeConfig.public.apiBase）：
 *   - 空值 / "fixtures" → 读本地夹具 apps/web/fixtures/（三场景各一份）
 *   - URL → 调真实 FastAPI
 */
import realFixture from "../../fixtures/evidence_real.json"
import conflictFixture from "../../fixtures/evidence_conflict.json"
import limitedFixture from "../../fixtures/evidence_limited.json"
import { normalizeEnvelope } from "../utils/evidence-envelope"
import type { EvidenceEnvelope } from "../utils/evidence-envelope"

export type ScenarioId = "real" | "conflict" | "limited"

export const SCENARIOS: Array<{ id: ScenarioId; label: string; demo: boolean }> = [
  { id: "real", label: "真实快照", demo: false },
  { id: "conflict", label: "演示·样本分歧", demo: true },
  { id: "limited", label: "演示·有限支持", demo: true },
]

const FIXTURES: Record<ScenarioId, unknown> = {
  real: realFixture,
  conflict: conflictFixture,
  limited: limitedFixture,
}

/** 按场景加载证据包络。 */
export async function loadEvidenceEnvelope(
  scenario: ScenarioId,
  query: string,
  apiBase: string,
): Promise<EvidenceEnvelope> {
  const useFixtures = apiBase.trim() === "" || apiBase.trim().toLowerCase() === "fixtures"
  if (useFixtures) {
    return normalizeEnvelope(FIXTURES[scenario], "本地 fixtures · 固定演示")
  }
  const base = apiBase.replace(/\/+$/, "")
  const url = scenario === "real"
    ? `${base}/api/evidence?query=${encodeURIComponent(query)}`
    : `${base}/api/evidence/demo?scenario=${scenario}`
  const raw = await $fetch<unknown>(url, { method: "GET" })
  return normalizeEnvelope(raw, `真实 API（${base}）`)
}
