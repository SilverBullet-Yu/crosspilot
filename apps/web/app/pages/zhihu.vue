<script setup lang="ts">
import { loadEvidenceEnvelope } from "../composables/useEvidence"
import type { ValidEvidenceCard } from "../utils/evidence-schema"
import { nextTabIndex } from "../utils/tab-navigation"

useHead({ title: "知乎观点入口 · CrossPilot 2.0" })

const product = "旅行收纳包"
const keywords = new Set([product, "旅行收纳", "收纳包", "travel organizer", "travel organiser"])
const titles: Record<string, string> = {
  capacity: "容量与随身携带之间的取舍",
  features: "扩容与全开口的使用经验",
  price: "关于德国站产品信息的中文经验",
}
const tabs = [{ id: "history", label: "历史摘录" }, { id: "live", label: "实时检索" }] as const
const activeTab = ref<(typeof tabs)[number]["id"]>("history")
const tabList = ref<HTMLDivElement | null>(null)
const keyword = ref(product)
const matched = ref(true)
const searchStatus = ref("")
const manualUrl = ref("")
const linkError = ref(false)
const workspaceSource = useState<{ title: string; url: string; excerpt?: string; claimId?: string } | null>("crosspilot-workspace-source", () => null)

const { data: snapshot } = await useAsyncData("crosspilot-zhihu-fixture", () =>
  loadEvidenceEnvelope("real", product, "fixtures"),
)
const cards = computed(() => snapshot.value?.l2Cards.filter((card) => card.level === "L2" && !card.is_demo_data) ?? [])

function searchHistory() {
  matched.value = keywords.has(keyword.value.normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " "))
  searchStatus.value = matched.value && cards.value.length
    ? `找到 ${cards.value.length} 条旅行收纳包历史摘录。`
    : "没有匹配的本地摘录。"
}

function moveTab(event: KeyboardEvent, index: number) {
  const next = nextTabIndex(tabs.map(() => ({})), index, event.key)
  const tab = next === null ? undefined : tabs[next]
  if (!tab) return
  event.preventDefault()
  activeTab.value = tab.id
  tabList.value?.querySelector<HTMLButtonElement>(`#zhv-tab-${tab.id}`)?.focus()
}

function cardTitle(card: ValidEvidenceCard) {
  return titles[card.claim_id ?? ""] ?? "知乎历史摘录"
}

function verifyCard(card: ValidEvidenceCard) {
  workspaceSource.value = {
    title: cardTitle(card), url: card.source_url, excerpt: card.excerpt, claimId: card.claim_id ?? undefined,
  }
  return navigateTo({
    path: "/workspace",
    query: { scenario: "real" },
    hash: card.claim_id ? `#hypo-${card.claim_id}` : "",
  })
}

function cleanZhihuUrl(raw: string): URL | null {
  const value = raw.trim()
  // Reject malformed authorities and any user-info before URL normalization.
  if (!/^https?:\/\/[^@\\/?#\s]+(?:[/?#]|$)/i.test(value) || /[\\\t\r\n]/.test(value)) return null
  try {
    const url = new URL(value)
    if (url.username || url.password || !/^(?:[a-z0-9-]+\.)*zhihu\.com$/i.test(url.hostname)) return null
    url.search = ""
    url.hash = ""
    return url
  } catch {
    return null
  }
}

function useManualLink() {
  const url = cleanZhihuUrl(manualUrl.value)
  linkError.value = !url
  if (!url) return
  workspaceSource.value = { title: "手动带入的知乎链接", url: url.href }
  return navigateTo("/workspace?scenario=real")
}
</script>

<template>
  <AppShell crumb="知乎观点入口">
    <div class="zhv">
      <header class="zhv-hero">
        <h1>这个知乎观点，<br>放到海外市场还成立吗？</h1>
        <div class="zhv-intro">
          <p>从中文经验里找一个值得验证的观点。</p>
          <p>拿到海外市场去核对，再决定它能不能成为卖点。</p>
        </div>
      </header>
      <div class="zhv-columns">
        <section aria-labelledby="zhv-find-heading">
          <header class="zhv-subhead">
            <h2 id="zhv-find-heading">先找一个值得验证的观点</h2>
            <p>查历史摘录，或把手头的知乎链接带进工作台。</p>
          </header>
          <div ref="tabList" class="zhv-tabs" role="tablist" aria-label="知乎观点查找方式">
            <button
              v-for="(tab, index) in tabs" :id="'zhv-tab-' + tab.id" :key="tab.id" type="button" role="tab"
              :aria-selected="activeTab === tab.id" :aria-controls="'zhv-' + tab.id" :tabindex="activeTab === tab.id ? 0 : -1"
              :data-testid="'zhihu-tab-' + tab.id" @click="activeTab = tab.id" @keydown="moveTab($event, index)"
            >{{ tab.label }}</button>
          </div>
          <div v-show="activeTab === 'history'" id="zhv-history" role="tabpanel" aria-labelledby="zhv-tab-history" data-testid="zhihu-history-panel">
            <form class="zhv-search zhv-form-row" role="search" aria-label="检索历史摘录" data-testid="zhihu-search-form" @submit.prevent="searchHistory">
              <label class="zhv-sr" for="zhv-keyword">商品关键词</label>
              <input id="zhv-keyword" v-model="keyword" type="search" placeholder="输入商品关键词，例如旅行收纳包" autocomplete="off" data-testid="zhihu-search-input">
              <button class="zhv-primary" type="submit">检索摘录</button>
            </form>
            <p class="zhv-notice"><strong>本地历史快照</strong> · 仅收录「旅行收纳包」摘录，不进行实时检索，来源未重新核验；L2 只用于提出问题，不参与消费者偏好判定。</p>
            <p class="zhv-sr" role="status" data-testid="zhihu-search-status">{{ searchStatus }}</p>
            <div v-if="matched && cards.length" class="zhv-results" data-testid="zhihu-results">
              <article v-for="card in cards" :key="card.source_url" class="zhv-card" data-testid="zhihu-source-card">
                <div class="zhv-meta">
                  <span class="zhv-tag">L2 · 历史摘录</span><span>知乎</span>
                  <time :datetime="card.published_on">{{ card.published_on }}</time><span>来源未重新核验</span>
                  <span>{{ card.language === 'zh-CN' ? '中文' : card.language }} · {{ card.sample_size === null ? '样本量未知·有偏差风险' : '样本 ' + card.sample_size }}</span>
                </div>
                <h3>{{ cardTitle(card) }}</h3>
                <blockquote :lang="card.language">{{ card.excerpt }}</blockquote>
                <div class="zhv-actions">
                  <a :href="card.source_url" target="_blank" rel="noopener noreferrer">查看来源原页 ↗</a>
                  <button class="zhv-light" type="button" data-testid="zhihu-use-source" @click="verifyCard(card)">验证这个观点 <span aria-hidden="true">→</span></button>
                </div>
              </article>
            </div>
            <div v-else class="zhv-panel zhv-message" data-testid="zhihu-empty">
              <strong>没有匹配的本地摘录</strong><p>当前仅收录「旅行收纳包」。可换用该关键词，或手动带入自己的知乎链接。</p>
            </div>
          </div>
          <div v-show="activeTab === 'live'" id="zhv-live" class="zhv-panel zhv-message" role="tabpanel" aria-labelledby="zhv-tab-live" tabindex="0" data-testid="zhihu-live-panel">
            <strong>实时检索不可用</strong><p>本页无法连接知乎实时检索，不会把历史快照当作实时结果。请切回历史摘录，或在下方手动带入链接。</p>
          </div>
          <section class="zhv-panel zhv-manual" aria-labelledby="zhv-manual-heading">
            <h2 id="zhv-manual-heading">手动带入知乎链接</h2>
            <p id="zhv-link-hint">仅把链接带入本地工作台，不抓取原文、不重新核验，也不会发布到知乎。</p>
            <form data-testid="zhihu-link-form" novalidate @submit.prevent="useManualLink">
              <label for="zhv-link">知乎链接</label>
              <div class="zhv-form-row">
                <input
                  id="zhv-link" v-model="manualUrl" type="url" placeholder="粘贴 https:// 开头的知乎链接" autocomplete="off"
                  :aria-describedby="linkError ? 'zhv-link-hint zhv-link-error' : 'zhv-link-hint'" :aria-invalid="linkError || undefined"
                  data-testid="zhihu-link-input" required @input="linkError = false"
                >
                <button class="zhv-primary" type="submit">带入工作台</button>
              </div>
              <p v-if="linkError" id="zhv-link-error" class="zhv-error" data-testid="zhihu-link-error" role="alert">请输入不含用户名或密码的 http 或 https 知乎链接（zhihu.com 或其子域名）。</p>
            </form>
          </section>
        </section>
        <aside aria-label="从知乎观点到海外验证">
          <section class="zhv-side-card">
            <h2>从讨论到验证，再回到讨论</h2>
            <ol class="zhv-steps">
              <li><span aria-hidden="true">01</span><div><strong>找到中文观点</strong><p>保留原始摘录与链接，把经验改写成问题。</p></div></li>
              <li><span aria-hidden="true">02</span><div><strong>去工作台核对</strong><p>查看目标市场反馈，分开看经验、消费者证据和监管资料。</p></div></li>
              <li><span aria-hidden="true">03</span><div><strong>带回证据与限制</strong><p>整理可追溯的发现，说明哪些还没验证。</p></div></li>
            </ol>
          </section>
          <section class="zhv-side-card">
            <h2>知乎小分栏</h2>
            <p>查看验证摘要如何嵌进讨论。仅预览，不发布。</p>
            <NuxtLink class="zhv-embed" to="/embed" data-testid="zhihu-embed">打开小分栏预览 <span aria-hidden="true">→</span></NuxtLink>
          </section>
        </aside>
      </div>
    </div>
  </AppShell>
</template>

<style scoped>
.zhv { width: calc(100% - 128px); max-width: 1152px; margin-inline: auto; padding-bottom: 60px; font-size: 14px; line-height: 1.6; overflow-wrap: anywhere; }
.zhv :where(h1, h2, h3, p, blockquote, ol) { margin: 0; }
.zhv-hero { display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: 24px; align-items: center; min-height: 196px; padding: 37px 0 43px; }
.zhv-hero h1 { font-size: 38px; line-height: 1.23; font-weight: 800; letter-spacing: -.035em; }
.zhv-intro { color: var(--ink-faint); font-size: 15px; line-height: 1.75; }
.zhv-columns { display: grid; grid-template-columns: minmax(0, 792fr) minmax(0, 280fr); gap: min(5vw, 64px); padding-right: 16px; align-items: start; }
.zhv h2 { font-size: 18px; line-height: 1.4; }
.zhv-subhead { min-height: 78px; padding-top: 10px; }
.zhv-subhead p { margin-top: 6px; color: var(--ink-faint); }
.zhv-tabs { display: flex; gap: 25px; min-height: 49px; border-bottom: 1px solid var(--line); }
.zhv button { font: inherit; cursor: pointer; }
.zhv-tabs button { padding: 0 2px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--ink-faint); }
.zhv-tabs button:hover { color: var(--accent-deep); }
.zhv-tabs button[aria-selected="true"] { border-color: var(--accent); color: var(--accent); font-weight: 700; }
.zhv-form-row { display: grid; grid-template-columns: minmax(0, 1fr) 114px; gap: 12px; }
.zhv-search { margin-top: 16px; }
.zhv input { display: block; min-width: 0; width: 100%; height: 46px; padding: 0 13px; border: 1px solid var(--line); border-radius: 7px; background: var(--panel); color: var(--ink); font: inherit; }
.zhv input::placeholder { color: var(--ink-faint); }
.zhv .zhv-primary { min-height: 46px; padding: 5px 10px; border: 1px solid var(--accent); border-radius: 7px; background: var(--accent); color: var(--accent-ink); font-weight: 700; }
.zhv-primary:hover { filter: brightness(.92); }
.zhv a { color: var(--accent-deep); text-underline-offset: 3px; }
.zhv a:hover { color: var(--accent); }
.zhv :is(button, a, input):focus-visible { outline-color: var(--accent); outline-offset: 3px; }
.zhv .zhv-notice { min-height: 52px; margin-top: 14px; padding: 11px 14px; border: 1px solid color-mix(in srgb, var(--accent) 16%, var(--panel)); border-radius: 8px; background: color-mix(in srgb, var(--accent) 8%, var(--panel)); color: var(--ink-faint); font-size: 13px; }
.zhv-notice strong { color: var(--ink); }
.zhv-results { display: grid; gap: 12px; margin-top: 17px; }
.zhv-card, .zhv-side-card, .zhv-panel { border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
.zhv-card { padding: 17px 19px; }
.zhv-meta { display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; color: var(--ink-faint); font-size: 12px; font-variant-numeric: tabular-nums; }
.zhv-tag { padding: 1px 6px; border-radius: 4px; background: color-mix(in srgb, var(--accent) 10%, var(--panel)); color: var(--accent-deep); font-weight: 700; }
.zhv-card h3 { margin-top: 8px; font-size: 16px; }
.zhv-card blockquote { margin-top: 5px; color: var(--ink-faint); }
.zhv-actions { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 4px 14px; margin-top: 12px; font-size: 13px; }
.zhv-actions :is(a, button) { display: inline-flex; align-items: center; min-height: 42px; }
.zhv .zhv-light { gap: 6px; padding: 3px 9px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel); color: var(--accent-deep); font-weight: 700; }
.zhv .zhv-light:hover { border-color: var(--accent); }
.zhv-panel { margin-top: 16px; padding: 18px; }
.zhv-panel p { margin-top: 5px; color: var(--ink-faint); }
.zhv-manual label { display: block; margin: 12px 0 4px; font-weight: 700; }
.zhv-manual .zhv-error { color: var(--c-bad); }
.zhv input[aria-invalid="true"] { border-color: var(--c-bad); }
.zhv-side-card { padding: 18px 17px; }
.zhv-side-card + .zhv-side-card { margin-top: 14px; }
.zhv-steps { padding: 0; list-style: none; }
.zhv-steps li { display: grid; grid-template-columns: 27px minmax(0, 1fr); gap: 9px; padding: 13px 0; border-bottom: 1px solid var(--line); }
.zhv-steps li:last-child { padding-bottom: 0; border-bottom: 0; }
.zhv-steps li > span { display: grid; place-items: center; width: 25px; height: 25px; border-radius: 6px; background: var(--accent-tint); color: var(--accent-deep); font-size: 12px; font-weight: 700; }
.zhv-steps p, .zhv-side-card > p { margin-top: 3px; color: var(--ink-faint); font-size: 13px; }
.zhv-embed { display: inline-flex; align-items: center; min-height: 42px; gap: 6px; font-weight: 700; text-decoration: none; }
.zhv-embed:hover { text-decoration: underline; }
.zhv-sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
@media (max-width: 1050px) {
  .zhv { width: calc(100% - 64px); }
  .zhv-columns { grid-template-columns: minmax(0, 1fr) minmax(0, 255px); gap: 24px; padding-right: 0; }
}
@media (max-width: 760px) {
  .zhv { width: calc(100% - 32px); padding-bottom: 34px; }
  .zhv-hero, .zhv-columns { grid-template-columns: minmax(0, 1fr); }
  .zhv-hero { min-height: 0; gap: 12px; padding: 32px 0 28px; }
  .zhv-hero h1 { font-size: clamp(25px, 7vw, 34px); }
  .zhv-intro { font-size: 14px; }
  .zhv-subhead { min-height: 0; padding: 0 0 12px; }
  .zhv-form-row { grid-template-columns: minmax(0, 1fr) auto; gap: 8px; }
}
</style>
