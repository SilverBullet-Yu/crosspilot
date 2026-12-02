<script setup lang="ts">
import {
  canConfirmOperatorTrial,
  emptyOperatorTrial,
  hasOperatorTrialContent,
  missingOperatorTrialFields,
  normalizeOperatorTrialRecord,
} from "../utils/operator-trial"
import {
  DECISION_OPTIONS,
  VALIDATION_ROUNDS_KEY,
  isPairedPrototype,
  normalizeValidationRounds,
} from "../utils/validation-round"
import type { ValidationRound } from "../utils/validation-round"

definePageMeta({ alias: ["/projects"] })

type ReadinessLevel = "blocked" | "exploratory" | "decision_ready" | "trial_complete"
type ReadinessCheckStatus = "pass" | "pending" | "fail"

interface ReadinessCheck {
  id: string
  label: string
  status: ReadinessCheckStatus
  detail: string
}

interface ClaimReadiness {
  claim_id: string
  state: string
  n_l1: number
  n_polarized: number
  review_pending: number
  confirmed_rounds: number
}

interface CaseReadiness {
  query: string
  market: string
  level: ReadinessLevel
  summary: string
  checks: ReadinessCheck[]
  claims: ClaimReadiness[]
  next_actions: string[]
  confirmed_rounds: number
  market_effect_claim_allowed: boolean
  snapshot_sha256: string | null
  rounds_archive_sha256: string | null
}

const READINESS_LABELS: Record<ReadinessLevel, string> = {
  blocked: "真实案例被阻塞",
  exploratory: "探索性样本",
  decision_ready: "样本可决策",
  trial_complete: "真实案例与试用闭环完成",
}

const READINESS_STATUS_LABELS: Record<ReadinessCheckStatus, string> = {
  pass: "通过",
  pending: "待完成",
  fail: "阻塞",
}

useHead({ title: "历史验证项目 · CrossPilot 2.0" })

const STORAGE_KEY = "crosspilot.operator-trial.v1"
const record = ref(emptyOperatorTrial())
const feedback = ref("")
const rounds = ref<ValidationRound[]>([])
const projectSearch = ref("")
const selectedProjectKey = ref<string | null>(null)
const roundFeedback = ref("")
const readiness = ref<CaseReadiness | null>(null)
const readinessLoading = ref(false)
const readinessFeedback = ref("")
const readinessClaimIds = ref("")
const apiBase = String(useRuntimeConfig().public.apiBase ?? "").replace(/\/$/, "")
const apiConfigured = computed(() => Boolean(apiBase) && apiBase !== "fixtures")
const missingFields = computed(() => missingOperatorTrialFields(record.value))
const isConfirmed = computed(
  () => record.value.confirmation === "confirmed" && canConfirmOperatorTrial(record.value),
)

const EXAMPLE_PRODUCT = "旅行收纳包"
const EXAMPLE_MARKET = "德国市场"
const roundDateFormat = new Intl.DateTimeFormat("zh-CN", {
  timeZone: "Asia/Shanghai",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
})

function marketLabel(market: string): string {
  if (market.toLowerCase() === "de") return "德国市场"
  return market.toUpperCase() || "未记录"
}

function scenarioLabel(scenario: string): string {
  switch (scenario) {
    case "real": return "真实快照场景"
    case "conflict": return "样本分歧演示"
    case "limited": return "有限支持演示"
    default: return scenario || "未记录场景"
  }
}

function formatRoundDate(value: string): string {
  const date = new Date(value)
  return Number.isFinite(date.getTime()) ? roundDateFormat.format(date) : "未记录"
}

const projects = computed(() => {
  const groups = new Map<string, { key: string; latest: ValidationRound; rounds: ValidationRound[] }>()
  for (const round of rounds.value) {
    const key = JSON.stringify([round.query, round.scenario, round.market.toLowerCase()])
    const group = groups.get(key)
    if (group) group.rounds.push(round)
    else groups.set(key, { key, latest: round, rounds: [round] })
  }
  return [...groups.values()]
})
const searchTerm = computed(() => projectSearch.value.trim().toLowerCase())
const matchingProjects = computed(() => projects.value.filter(({ latest, rounds: projectRounds }) => [
  latest.query,
  scenarioLabel(latest.scenario),
  latest.scenario,
  marketLabel(latest.market),
  latest.market,
  ...projectRounds.map((round) => round.hypothesisTitle),
].some((value) => value.toLowerCase().includes(searchTerm.value))))
const showExample = computed(() => [EXAMPLE_PRODUCT, EXAMPLE_MARKET, "示例", "de"]
  .some((value) => value.includes(searchTerm.value)))
const selectedProject = computed(() => projects.value.find(({ key }) => key === selectedProjectKey.value))
const visibleRounds = computed(() => selectedProject.value?.rounds ?? rounds.value)

async function viewProjectRounds(key: string) {
  selectedProjectKey.value = key
  await nextTick()
  const heading = document.getElementById("rounds-title")
  heading?.focus({ preventScroll: true })
  heading?.scrollIntoView({ block: "start" })
}

onMounted(async () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) record.value = normalizeOperatorTrialRecord(JSON.parse(saved))
  } catch {
    feedback.value = "本地记录读取失败，可重新填写"
  }
  try {
    rounds.value = normalizeValidationRounds(JSON.parse(localStorage.getItem(VALIDATION_ROUNDS_KEY) ?? "[]"))
      .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
  } catch {
    rounds.value = []
  }
  try {
    const workspace = JSON.parse(
      localStorage.getItem("crosspilot.workbench.real.旅行收纳包") ?? "{}",
    ) as { hypotheses?: Array<{ id?: unknown }> }
    if (Array.isArray(workspace.hypotheses)) {
      readinessClaimIds.value = workspace.hypotheses
        .map((item) => item.id)
        .filter((id): id is string => typeof id === "string" && /^[a-z0-9][a-z0-9_-]{0,63}$/.test(id))
        .join(", ")
    }
  } catch {
    readinessClaimIds.value = ""
  }
  await loadReadiness()
})

async function loadReadiness() {
  if (!apiConfigured.value) return
  readinessLoading.value = true
  readinessFeedback.value = ""
  try {
    const params = new URLSearchParams({ query: "旅行收纳包" })
    for (const claimId of readinessClaimIds.value.split(/[,，\n]/)) {
      if (claimId.trim()) params.append("claim_id", claimId.trim())
    }
    const response = await fetch(`${apiBase}/api/case/readiness?${params.toString()}`)
    if (!response.ok) {
      throw new Error(
        response.status === 409
          ? "真实案例审计数据损坏，请检查 L1 快照或轮次归档"
          : `真实案例审计读取失败（HTTP ${response.status}）`,
      )
    }
    const payload = await response.json() as CaseReadiness
    const validCheck = (check: ReadinessCheck) =>
      typeof check?.id === "string" &&
      typeof check?.label === "string" &&
      typeof check?.detail === "string" &&
      ["pass", "pending", "fail"].includes(check?.status)
    const validClaim = (claim: ClaimReadiness) =>
      typeof claim?.claim_id === "string" &&
      typeof claim?.state === "string" &&
      [claim?.n_l1, claim?.n_polarized, claim?.review_pending, claim?.confirmed_rounds]
        .every((value) => Number.isFinite(value) && value >= 0)
    if (
      typeof payload !== "object" || payload === null ||
      typeof payload.query !== "string" ||
      typeof payload.market !== "string" ||
      typeof payload.summary !== "string" ||
      !["blocked", "exploratory", "decision_ready", "trial_complete"].includes(payload.level) ||
      (payload.snapshot_sha256 !== null && !/^[0-9a-f]{64}$/.test(payload.snapshot_sha256)) ||
      (payload.rounds_archive_sha256 !== null && !/^[0-9a-f]{64}$/.test(payload.rounds_archive_sha256)) ||
      !Array.isArray(payload.checks) || !payload.checks.every(validCheck) ||
      !Array.isArray(payload.claims) || !payload.claims.every(validClaim) ||
      !Array.isArray(payload.next_actions) || !payload.next_actions.every((action) => typeof action === "string") ||
      !Number.isFinite(payload.confirmed_rounds) ||
      typeof payload.market_effect_claim_allowed !== "boolean"
    ) {
      throw new Error("真实案例审计响应格式不正确")
    }
    readiness.value = payload
  } catch (error) {
    readiness.value = null
    readinessFeedback.value = error instanceof Error ? error.message : "真实案例审计读取失败"
  } finally {
    readinessLoading.value = false
  }
}

function saveRecord() {
  if (record.value.confirmation === "confirmed" && !canConfirmOperatorTrial(record.value)) {
    feedback.value = `还不能标记运营已确认，缺少：${missingFields.value.join("、")}`
    return
  }
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(record.value))
    feedback.value = "已保存到本地浏览器，未上传"
  } catch {
    feedback.value = "保存失败，请使用导出 JSON"
  }
}

function exportRecord() {
  if (!hasOperatorTrialContent(record.value)) {
    feedback.value = "请先填写试用记录，再导出 JSON"
    return
  }
  if (record.value.confirmation === "confirmed" && !canConfirmOperatorTrial(record.value)) {
    feedback.value = `不完整记录不能导出为已确认，缺少：${missingFields.value.join("、")}`
    return
  }
  const blob = new Blob([JSON.stringify(record.value, null, 2)], { type: "application/json" })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = isConfirmed.value
    ? "crosspilot-operator-trial.json"
    : record.value.isDemo
      ? "crosspilot-operator-trial-demo-draft.json"
      : "crosspilot-operator-trial-draft.json"
  link.click()
  URL.revokeObjectURL(url)
  feedback.value = isConfirmed.value
    ? "已导出运营已确认记录"
    : `已导出待确认草稿；仍缺：${missingFields.value.join("、") || "运营确认"}`
}

function decisionLabel(round: ValidationRound): string {
  return DECISION_OPTIONS.find((option) => option.value === round.decision)?.label ?? "待决定"
}

function prototypeSummary(round: ValidationRound): string {
  if (!round.prototype) return round.observation
  if (isPairedPrototype(round.prototype)) {
    const prototype = round.prototype
    return [
      round.observation,
      `测试组=${prototype.groupId}；参与者=${prototype.participantCode}；顺序=${prototype.order || "待记录"}`,
      `多隔层版装什么=${prototype.conditions.multi_compartment.itemsLoaded}；怎么取=${prototype.conditions.multi_compartment.retrieval}；哪里麻烦=${prototype.conditions.multi_compartment.friction}`,
      `开放空间版装什么=${prototype.conditions.open_space.itemsLoaded}；怎么取=${prototype.conditions.open_space.retrieval}；哪里麻烦=${prototype.conditions.open_space.friction}`,
    ].filter(Boolean).join("\n")
  }
  return [
    round.observation,
    `旧版混合记录（不构成双条件证据）：参与者=${round.prototype.participantCode}；装什么=${round.prototype.legacy.itemsLoaded}；怎么取=${round.prototype.legacy.retrieval}；哪里麻烦=${round.prototype.legacy.friction}`,
  ].filter(Boolean).join("\n")
}

function useRound(round: ValidationRound) {
  record.value = {
    trialDate: round.createdAt.slice(0, 10),
    operatorRole: round.owner || "待填写",
    productMarket: `${round.query} × 德国`,
    evidenceRefs: round.evidenceRefs.startsWith(`claim_id=${round.claimId}`)
      ? round.evidenceRefs
      : `claim_id=${round.claimId}; ${round.evidenceRefs}`,
    decision: `${decisionLabel(round)}：${round.rationale || "待补充理由"}`,
    prototypeObservation: prototypeSummary(round) || "待补充观察",
    nextAction: `${round.nextAction || "待补充下一步"}${round.owner ? `（${round.owner}）` : ""}`,
    confirmation: "pending",
    sourceScenario: round.scenario,
    sourceRoundId: round.id,
    isDemo: round.scenario !== "real",
  }
  feedback.value = record.value.isDemo
    ? "已填入演示轮次草稿；演示来源不得标记为真人运营确认"
    : "已填入上方试用总结；请补齐运营角色并重新确认"
  document.getElementById("trial-title")?.scrollIntoView({ behavior: "smooth", block: "start" })
}

function exportRounds() {
  if (!rounds.value.length) {
    roundFeedback.value = "当前没有可导出的验证轮次"
    return
  }
  const blob = new Blob([
    JSON.stringify({ schema_version: 1, source: "crosspilot_validation_rounds", rounds: rounds.value }, null, 2),
  ], { type: "application/json" })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = "crosspilot-validation-rounds.json"
  link.click()
  URL.revokeObjectURL(url)
  roundFeedback.value = `已导出 ${rounds.value.length} 轮验证记录`
}

function clearRecord() {
  if (!window.confirm("确定清空本机运营试用记录？此操作只影响当前浏览器，无法撤销，也不会删除已导出的 JSON 或服务端数据。")) return
  record.value = emptyOperatorTrial()
  try {
    localStorage.removeItem(STORAGE_KEY)
  } catch {
    feedback.value = "本地记录已清空"
    return
  }
  feedback.value = "本地记录已清空"
}
</script>

<template>
  <AppShell crumb="历史验证项目">
    <div class="projects-page">
      <CpPageHeader class="projects-heading" title="历史验证项目" description="保留每一次假设，回看每一步判断。">
        <template #actions>
          <CpButton to="/workspace?mode=new"><span aria-hidden="true">＋</span> 新建验证项目</CpButton>
        </template>
      </CpPageHeader>
      <CpNotice class="projects-note" role="note">
        <svg class="projects-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M8 3h8M9 3v6l-5 9a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-5-9V3M8 15h8" />
        </svg>
        项目按当前浏览器保存的验证轮次汇总，不读取线上项目历史。「预置示例」不属于本机记录。
      </CpNotice>
      <section class="projects-panel" aria-labelledby="projects-title">
        <div class="projects-toolbar">
          <h2 id="projects-title">我的项目 <span class="projects-count num" aria-live="polite" :aria-label="`匹配的本机项目：${matchingProjects.length}`">{{ matchingProjects.length }}</span></h2>
          <label class="projects-search">
            <svg class="projects-icon" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="10.5" cy="10.5" r="6.5" />
              <path d="m16 16 4.5 4.5" />
            </svg>
            <input v-model="projectSearch" type="search" aria-label="搜索项目或目标市场" placeholder="搜索项目或目标市场" autocomplete="off" data-testid="projects-search-input" />
          </label>
        </div>
        <div class="projects-scroll" tabindex="0" role="region" aria-label="项目列表，可横向滚动">
          <table class="projects-table" data-testid="projects-list">
            <thead>
              <tr>
                <th scope="col">项目名称 / 商品</th>
                <th scope="col">目标市场</th>
                <th scope="col">最近轮次（北京时间）</th>
                <th scope="col">记录来源</th>
                <th scope="col">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="project in matchingProjects" :key="project.key">
                <th scope="row">
                  <div class="projects-identity">
                    <span class="projects-folder" aria-hidden="true">▱</span>
                    <div>
                      <strong>{{ project.latest.query || "未记录商品" }} · 卖点验证</strong>
                      <span>{{ scenarioLabel(project.latest.scenario) }} · {{ project.rounds.length }} 轮验证</span>
                    </div>
                  </div>
                </th>
                <td>{{ marketLabel(project.latest.market) }}</td>
                <td class="num">{{ formatRoundDate(project.latest.createdAt) }}</td>
                <td><span class="projects-source">本机记录</span></td>
                <td><button type="button" class="projects-link" @click="viewProjectRounds(project.key)">查看轮次 <span aria-hidden="true">↓</span></button></td>
              </tr>
            </tbody>
            <tbody v-if="showExample" aria-label="预置示例">
              <tr>
                <th scope="row">
                  <div class="projects-identity">
                    <span class="projects-folder" aria-hidden="true">▱</span>
                    <div><strong>{{ EXAMPLE_PRODUCT }} · 卖点验证</strong><span>内置演示 · 3 条模拟假设</span></div>
                  </div>
                </th>
                <td>{{ EXAMPLE_MARKET }}</td>
                <td>—（示例记录）</td>
                <td><span class="projects-source projects-source--example">预置示例</span></td>
                <td><NuxtLink class="projects-link" to="/workspace?demo=1">查看项目 <span aria-hidden="true">↗</span></NuxtLink></td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-if="!matchingProjects.length && !showExample" class="projects-empty" data-testid="projects-empty" role="status">
          没有匹配的项目，请更换商品关键词或目标市场。
        </p>
        <p class="projects-end">
          {{ projects.length ? "选择「查看轮次」可回看对应卖点与验证记录。" : "本机暂无项目；发起验证并保存轮次后，记录会出现在这里。" }}
        </p>
      </section>
    </div>

    <div class="history history--audit">
      <section class="trial trial--readiness" aria-labelledby="readiness-title">
        <header class="trial__header">
          <div>
            <p class="trial__eyebrow">真实案例 · 服务端门禁</p>
            <h2 id="readiness-title">完成状态审计</h2>
          </div>
          <CpStatusPill v-if="readiness" :tone="readiness.level === 'trial_complete' ? 'ok' : 'warn'">
            {{ READINESS_LABELS[readiness.level] }}
          </CpStatusPill>
        </header>
        <p class="trial__hint">
          只审计授权德国 L1、逐条出处、人工复核、样本门禁与 real 场景运营轮次；轮次须引用同卖点真实 review_id + source_url，并绑定当前 L1 snapshot_sha256。审计结果同时绑定 L1 snapshot_sha256 与轮次归档 rounds_archive_sha256，演示评论和演示轮次不计入真实案例完成。
        </p>
        <CpField label="审计卖点（逗号分隔，留空=全部）" class="trial__field readiness__scope">
          <input v-model="readinessClaimIds" placeholder="capacity, features, price 或自定义 claim_id" />
        </CpField>
        <p v-if="!apiConfigured" class="trial__empty">
          当前为 fixtures 演示模式，未读取服务端真实案例门禁。配置 NUXT_PUBLIC_API_BASE 后可查看真实审计结果。
        </p>
        <p v-else-if="readinessLoading" class="trial__empty" role="status">正在读取真实案例审计…</p>
        <p v-else-if="readinessFeedback" class="trial__feedback" role="alert">{{ readinessFeedback }}</p>
        <template v-else-if="readiness">
          <p class="readiness__summary">{{ readiness.summary }}</p>
          <p v-if="readiness.snapshot_sha256" class="trial__hint">
            审计依据快照：<span class="num">{{ readiness.snapshot_sha256 }}</span>
          </p>
          <p v-else class="trial__hint">当前未加载已验证 L1 快照，审计结论不绑定具体证据版本。</p>
          <p v-if="readiness.rounds_archive_sha256" class="trial__hint">
            运营轮次归档：<span class="num">{{ readiness.rounds_archive_sha256 }}</span>
          </p>
          <p v-else class="trial__hint">当前无已验证运营轮次归档。</p>
          <ul class="readiness__checks">
            <li
              v-for="check in readiness.checks"
              :key="check.id"
              class="readiness__check"
              :class="`readiness__check--${check.status}`"
            >
              <strong>{{ READINESS_STATUS_LABELS[check.status] }} · {{ check.label }}</strong>
              <span>{{ check.detail }}</span>
            </li>
          </ul>
          <div class="readiness__claims" aria-label="逐卖点审计">
            <article v-for="claim in readiness.claims" :key="claim.claim_id">
              <strong>{{ claim.claim_id }}</strong>
              <span>L1 {{ claim.n_l1 }} · 极性 n={{ claim.n_polarized }} · 待复核 {{ claim.review_pending }} · 已确认 {{ claim.confirmed_rounds }}</span>
            </article>
          </div>
          <h3 class="readiness__subtitle">下一步</h3>
          <ol class="readiness__actions">
            <li v-for="action in readiness.next_actions" :key="action">{{ action }}</li>
          </ol>
          <p class="readiness__boundary">即使达到 trial_complete，也不得把当前样本外推为总体消费者偏好或市场效果。</p>
        </template>
        <div v-if="apiConfigured" class="trial__actions">
          <CpButton variant="ghost" size="sm" :disabled="readinessLoading" @click="loadReadiness">
            重新读取审计
          </CpButton>
        </div>
      </section>

      <section class="trial trial--rounds" aria-labelledby="rounds-title">
        <header class="trial__header">
          <div>
            <p class="trial__eyebrow">本地轮次 · 不覆盖旧记录</p>
            <h2 id="rounds-title" tabindex="-1">验证轮次</h2>
          </div>
          <span class="trial__badge">{{ visibleRounds.length }} 轮</span>
        </header>
        <p class="trial__hint">
          从工作台按假设追加的观察、决定与下一步。轮次可回看和导出；填入下方总结后仍需人工确认，未确认轮次不代表真人试用完成。
        </p>
        <div v-if="selectedProject" class="projects-round-filter" role="group" aria-label="当前项目筛选">
          <span>{{ selectedProject.latest.query || "未记录商品" }} · {{ scenarioLabel(selectedProject.latest.scenario) }} · {{ marketLabel(selectedProject.latest.market) }}</span>
          <CpButton variant="ghost" size="sm" @click="selectedProjectKey = null">显示全部轮次</CpButton>
        </div>
        <div v-if="visibleRounds.length" class="trial__round-list">
          <article v-for="round in visibleRounds" :key="round.id" class="trial__round">
            <header>
              <span class="num">{{ round.createdAt.replace("T", " ").slice(0, 16) }} · {{ round.scenario }}</span>
              <CpStatusPill :tone="round.confirmation === 'confirmed' ? 'ok' : 'warn'">
                {{ round.confirmation === "confirmed" ? "运营已确认" : "待确认" }}
              </CpStatusPill>
            </header>
            <h3>{{ round.hypothesisTitle }} <small>{{ round.claimId }}</small></h3>
            <p><strong>{{ decisionLabel(round) }}</strong> · {{ round.rationale || "待补充理由" }}</p>
            <p>{{ round.observation || "待补充观察" }}</p>
            <details v-if="round.prototype" class="trial__prototype">
              <summary>{{ isPairedPrototype(round.prototype) ? "同组双条件原型测试记录" : "旧版原型混合记录（不构成双条件证据）" }}</summary>
              <template v-if="isPairedPrototype(round.prototype)">
                <p>测试组：{{ round.prototype.groupId }}；参与者：{{ round.prototype.participantCode }}；顺序：{{ round.prototype.order === "multi_first" ? "多隔层优先" : round.prototype.order === "open_first" ? "开放空间优先" : "待记录" }}</p>
                <div class="wb__prototype-result">
                  <section>
                    <h5>多隔层版</h5>
                    <p><strong>装什么：</strong>{{ round.prototype.conditions.multi_compartment.itemsLoaded }}</p>
                    <p><strong>怎么取：</strong>{{ round.prototype.conditions.multi_compartment.retrieval }}</p>
                    <p><strong>哪里麻烦：</strong>{{ round.prototype.conditions.multi_compartment.friction }}</p>
                  </section>
                  <section>
                    <h5>开放空间版</h5>
                    <p><strong>装什么：</strong>{{ round.prototype.conditions.open_space.itemsLoaded }}</p>
                    <p><strong>怎么取：</strong>{{ round.prototype.conditions.open_space.retrieval }}</p>
                    <p><strong>哪里麻烦：</strong>{{ round.prototype.conditions.open_space.friction }}</p>
                  </section>
                </div>
              </template>
              <div v-else>
                <p>参与者：{{ round.prototype.participantCode }}；顺序：{{ round.prototype.order === "multi_first" ? "多隔层优先" : round.prototype.order === "open_first" ? "开放空间优先" : "待记录" }}</p>
                <p><strong>装什么：</strong>{{ round.prototype.legacy.itemsLoaded }}</p>
                <p><strong>怎么取：</strong>{{ round.prototype.legacy.retrieval }}</p>
                <p><strong>哪里麻烦：</strong>{{ round.prototype.legacy.friction }}</p>
              </div>
            </details>
            <p v-if="round.nextAction"><strong>下一步：</strong>{{ round.nextAction }}{{ round.owner ? `（${round.owner}）` : "" }}</p>
            <details>
              <summary>证据依据</summary>
              <p>{{ round.evidenceRefs }}</p>
            </details>
            <CpButton variant="ghost" size="sm" @click="useRound(round)">填入下方试用总结</CpButton>
          </article>
        </div>
        <p v-else class="trial__empty">暂无验证轮次；请先在工作台记录一次假设验证。</p>
        <div class="trial__actions">
          <CpButton variant="ghost" size="sm" @click="exportRounds">导出全部轮次 JSON</CpButton>
        </div>
        <p v-if="roundFeedback" class="trial__feedback" role="status">{{ roundFeedback }}</p>
      </section>

      <section class="trial" aria-labelledby="trial-title">
        <header class="trial__header">
          <div>
            <p class="trial__eyebrow">本地记录 · 不上传</p>
            <h2 id="trial-title">运营试用记录</h2>
          </div>
          <span class="trial__badge">{{ isConfirmed ? "运营已确认" : "待人工确认" }}</span>
        </header>
        <p class="trial__hint">
          记录运营角色、证据依据与最终决定。不要填写评论作者姓名、邮箱或其他个人信息；本地保存不等于已完成真人试用。完整填写后方可标记「运营已确认」，不完整记录只能导出为待确认草稿。
        </p>
        <p v-if="record.sourceRoundId" class="trial__hint">
          来源轮次：<span class="num">{{ record.sourceRoundId }}</span> · 场景 {{ record.sourceScenario || "未记录" }}
        </p>
        <p v-if="record.isDemo" class="trial__feedback" role="alert">
          当前记录来自演示轮次，只能导出为演示草稿，不得标记为真人运营确认。
        </p>
        <div class="trial__grid">
          <CpField label="试用日期" class="trial__field">
            <input v-model="record.trialDate" type="date" />
          </CpField>
          <CpField label="运营角色" class="trial__field">
            <input v-model="record.operatorRole" type="text" placeholder="如：德国站品牌运营" />
          </CpField>
          <CpField label="真实商品与市场" class="trial__field trial__field--wide">
            <input v-model="record.productMarket" type="text" />
          </CpField>
          <CpField label="依据哪些证据 ID / 链接" class="trial__field trial__field--wide">
            <textarea v-model="record.evidenceRefs" rows="3" placeholder="填写工作台中的 claim_id、review_id 或来源链接" />
          </CpField>
          <CpField label="运营决定" class="trial__field trial__field--wide">
            <textarea v-model="record.decision" rows="3" placeholder="保留、修改或暂停哪个卖点？为什么？" />
          </CpField>
          <CpField label="原型测试观察" class="trial__field trial__field--wide">
            <textarea v-model="record.prototypeObservation" rows="4" placeholder="记录装什么、怎么取、哪里麻烦，以及两种原型的差异" />
          </CpField>
          <CpField label="下一步与负责人" class="trial__field trial__field--wide">
            <textarea v-model="record.nextAction" rows="3" />
          </CpField>
          <CpField label="确认状态" class="trial__field">
            <select v-model="record.confirmation">
              <option value="pending">待确认</option>
              <option value="confirmed">运营已确认</option>
            </select>
          </CpField>
        </div>
        <div class="trial__actions">
          <CpButton @click="saveRecord">保存本地记录</CpButton>
          <CpButton variant="ghost" @click="exportRecord">导出 JSON</CpButton>
          <CpButton variant="ghost" @click="clearRecord">清空</CpButton>
        </div>
        <p v-if="feedback" class="trial__feedback" role="status">{{ feedback }}</p>
      </section>
    </div>
  </AppShell>
</template>

<style scoped>
.projects-page {
  max-width: calc(var(--frame-width) + 2 * var(--frame-gutter));
  margin-inline: auto;
  padding: 45px var(--frame-gutter) 0;
}
.projects-heading { align-items: center; margin-bottom: 28px; }
.projects-heading :deep(.cp-page-header__title) { line-height: 44px; letter-spacing: -.035em; font-weight: var(--weight-heavy); }
.projects-heading :deep(.cp-page-header__description) { margin-top: var(--space-1); line-height: 21px; }
.projects-heading :deep(.btn) { min-height: 43px; }
.projects-note {
  margin-bottom: 22px;
  border-color: transparent;
  background: var(--accent-tint);
  color: var(--accent-deep);
  font-size: var(--text-body-sm);
  line-height: 20px;
}
.projects-icon {
  width: 17px;
  height: 17px;
  flex: none;
  vertical-align: -.2em;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.projects-note .projects-icon { margin-right: var(--space-1); }
.projects-panel {
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--panel);
}
.projects-toolbar { display: flex; align-items: center; justify-content: space-between; gap: var(--space-3); padding: 16px 22px; }
.projects-toolbar h2 { margin: 0; font-size: var(--text-body); }
.projects-count, .projects-source {
  display: inline-block;
  padding: 2px 6px;
  border-radius: 4px;
  background: var(--accent-tint);
  color: var(--accent-deep);
  font-size: var(--text-caption);
  font-weight: var(--weight-medium);
}
.projects-count { margin-left: var(--space-1); }
.projects-source--example { background: var(--c-demo-tint); color: var(--c-demo); }
.projects-search {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: min(100%, 212px);
  min-height: 42px;
  padding-inline: 10px;
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  color: var(--ink-soft);
}
.projects-search:focus-within { outline: 2px solid var(--accent); outline-offset: 2px; }
.projects-search input {
  align-self: stretch;
  width: 100%;
  min-width: 0;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--ink);
  font: inherit;
  font-size: var(--text-body-sm);
}
.projects-search input:focus { outline: none; }
.projects-scroll { min-width: 0; max-width: 100%; overflow-x: auto; }
.projects-scroll:focus-visible { outline-offset: -2px; }
.projects-table {
  width: 100%;
  min-width: 740px;
  border-collapse: collapse;
  table-layout: fixed;
  text-align: left;
  color: var(--ink-soft);
  font-size: var(--text-body-sm);
}
.projects-table thead th {
  padding: 14px 10px;
  border-block: 1px solid var(--line);
  background: var(--panel-soft);
  font-weight: var(--weight-medium);
}
.projects-table :is(tbody th, td) { padding: 20px 10px; border-bottom: 1px solid var(--line); overflow-wrap: anywhere; }
.projects-table :is(th, td):first-child { padding-left: 22px; }
.projects-table :is(th, td):last-child { padding-right: 16px; }
.projects-table thead th:nth-child(1) { width: 43%; }
.projects-table thead th:nth-child(2) { width: 18%; }
.projects-table thead th:nth-child(3) { width: 16%; }
.projects-table thead th:nth-child(4) { width: 11%; }
.projects-table thead th:nth-child(5) { width: 12%; }
.projects-identity { display: flex; align-items: center; gap: var(--space-3); font-weight: 400; }
.projects-identity > div { min-width: 0; }
.projects-identity strong { display: block; margin-bottom: 2px; color: var(--ink); font-size: var(--text-body); }
.projects-folder {
  display: grid;
  width: 41px;
  height: 43px;
  flex: none;
  place-items: center;
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  background: var(--accent-tint);
  color: var(--accent-deep);
  font-size: var(--text-card);
}
.projects-link {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 42px;
  padding: 0;
  border: 0;
  background: none;
  color: var(--accent-deep);
  font: inherit;
  white-space: nowrap;
  text-decoration: none;
  cursor: pointer;
}
.projects-link:hover { text-decoration: underline; }
.projects-end, .projects-empty { margin: 0; color: var(--ink-soft); }
.projects-end { padding: 15px 22px; font-size: var(--text-caption); }
.projects-empty { padding: 24px; border-bottom: 1px solid var(--line); text-align: center; font-size: var(--text-body-sm); }
.history--audit { padding-top: 0; overflow-wrap: anywhere; }
#rounds-title { scroll-margin-top: calc(var(--topbar-h) + var(--space-4)); }
.projects-round-filter { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2) var(--space-3); color: var(--ink-soft); font-size: var(--text-body-sm); }

@media (min-width: 541px) and (max-width: 760px) {
  .projects-heading { align-items: center; flex-direction: row; }
}
@media (max-width: 540px) {
  .projects-page { padding-top: 25px; }
  .projects-heading, .projects-toolbar { align-items: flex-start; }
  .projects-heading { gap: var(--space-3); margin-bottom: var(--space-5); }
  .projects-heading :deep(.cp-page-header__title) { font-size: 26px; line-height: 1.3; }
  .projects-note { padding: 10px; }
  .projects-toolbar { flex-direction: column; padding: var(--space-4); }
}
</style>
