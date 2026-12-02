<script setup lang="ts">
import { loadEvidenceEnvelope } from "../composables/useEvidence"

useHead({ title: "中文经验与德国监管资料 · CrossPilot 2.0" })

const product = "旅行收纳包"
const keywords = new Set([product, "旅行收纳", "收纳包", "travel organizer", "travel organiser"])
const keyword = ref(product)
const matched = ref(true)
const searchStatus = ref("")
const l2Titles: Record<string, string> = {
  capacity: "容量与随身携带之间的取舍",
  features: "扩容与全开口的使用经验",
  price: "关于德国站产品信息的中文经验",
}
const l3Titles: Record<string, string> = {
  "10093715": "洗澡玩具套装：小部件脱落",
  "10098285": "含氟化合物：REACH 与 POP 法规记录",
  "10098301": "含氟化合物：POPs 法规记录",
  "10098300": "含氟化合物：POP 法规记录",
  "10098684": "玩具塑料：DEHP 含量",
  "10097149": "可拆落的挂钩与软管接头",
  "10097290": "可拆落小部件与标签信息",
  "10097380": "玩具背包：过长背带与可触及填充物",
}

const { data: snapshot } = await useAsyncData("crosspilot-research-fixture", () =>
  loadEvidenceEnvelope("real", product, "fixtures"),
)
const l2Cards = computed(() => snapshot.value?.l2Cards.filter((card) => card.level === "L2" && !card.is_demo_data) ?? [])
const l3Cards = computed(() => snapshot.value?.cards.filter((card) => card.level === "L3" && !card.is_demo_data) ?? [])
const columns = computed(() => [
  { id: "l2", heading: "L2 · 中文侧经验", help: "知乎历史摘录，只用于发起问题，不代表德国消费者偏好。", badge: "L2 · 中文经验", source: "知乎", cards: l2Cards.value },
  { id: "l3", heading: "L3 · 德国监管语境", help: "欧盟 Safety Gate 历史候选，不表示当前商品涉事。", badge: "L3 · 监管语境", source: "EU Safety Gate", cards: l3Cards.value },
])
const questions = computed(() => snapshot.value?.questions.map(({ text, source }) => ({
  title: text.match(/知乎经验涉及「([^」]+)」/)?.[1] ?? (text.includes("L3") ? "监管记录只是风险线索" : "德国市场一手样本缺口"),
  text: text.replace(/^（[^）]+）/, ""),
  source,
  links: [...new Set((source.match(/https?:\/\/[^\s；;]+/gi) ?? []).map((url) => url.replace(/[:：]+$/, "")))],
})) ?? [])

function searchResearch() {
  matched.value = keywords.has(keyword.value.normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " "))
  searchStatus.value = matched.value && (l2Cards.value.length || l3Cards.value.length)
    ? "找到 " + l2Cards.value.length + " 条 L2 和 " + l3Cards.value.length + " 条 L3 历史快照。"
    : "没有匹配的本地资料。"
}
</script>

<template>
  <AppShell crumb="中文经验与监管资料">
    <div class="rsv">
      <header class="rsv-hero">
        <div><h1>中文经验与德国监管资料</h1><p>对照中文侧经验和德国市场监管语境，把线索拆成要验证的问题。</p></div>
        <NuxtLink class="rsv-primary" to="/workspace?demo=1" data-testid="research-workspace">去验证卖点 <span aria-hidden="true">&nbsp;→</span></NuxtLink>
      </header>
      <aside class="rsv-boundary" aria-labelledby="rsv-boundary-heading" data-testid="research-boundary">
        <h2 id="rsv-boundary-heading">证据边界 · 本地历史快照</h2>
        <p>L2 中文经验和 L3 监管语境只用于提出待验证问题，<strong>不参与消费者偏好判定</strong>。</p>
        <p>来源未重新核验。监管候选是历史记录，不表示当前商品涉事。</p>
      </aside>
      <section class="rsv-search" aria-labelledby="rsv-search-heading">
        <h2 id="rsv-search-heading">按商品关键词查资料</h2>
        <p id="rsv-search-help">仅检索本地「旅行收纳包 × 德国」快照，不进行实时检索。</p>
        <form class="rsv-form" role="search" aria-label="检索历史资料" data-testid="research-search-form" @submit.prevent="searchResearch">
          <label class="rsv-sr" for="rsv-keyword">商品关键词</label>
          <input id="rsv-keyword" v-model="keyword" type="search" placeholder="输入商品关键词，例如旅行收纳包" aria-describedby="rsv-search-help" autocomplete="off" data-testid="research-search-input">
          <button class="rsv-primary" type="submit">检索资料</button>
        </form>
        <p class="rsv-sr" role="status" data-testid="research-search-status">{{ searchStatus }}</p>
      </section>
      <div v-if="matched && (l2Cards.length || l3Cards.length)" class="rsv-results" data-testid="research-results">
        <p class="rsv-summary"><strong>旅行收纳包 · 德国市场</strong><span>本地快照：L2 {{ l2Cards.length }} 条 · L3 {{ l3Cards.length }} 条</span></p>
        <div class="rsv-columns">
          <section v-for="column in columns" :key="column.id" :aria-labelledby="'rsv-' + column.id + '-heading'">
            <header class="rsv-col-head"><h2 :id="'rsv-' + column.id + '-heading'">{{ column.heading }}</h2><p>{{ column.help }}</p></header>
            <div class="rsv-cards">
              <article v-for="card in column.cards" :key="card.source_url" class="rsv-card" :data-testid="'research-' + column.id + '-card'">
                <div class="rsv-meta">
                  <span class="rsv-badge" :class="{ 'rsv-badge-reg': column.id === 'l3' }">{{ column.badge }}</span>
                  <span>{{ column.source }}</span><time :datetime="card.published_on">{{ card.published_on }}</time>
                  <span>{{ card.language === 'zh-CN' ? '中文' : card.language === 'en' ? '英语' : card.language }} · {{ card.sample_size === null ? '样本量未知·有偏差风险' : '样本 ' + card.sample_size }}</span>
                </div>
                <h3>{{ column.id === 'l2' ? (l2Titles[card.claim_id ?? ''] ?? '知乎历史摘录') : (l3Titles[card.source_url.split('/').pop() ?? ''] ?? '监管历史候选') }}</h3>
                <blockquote :lang="card.language">{{ card.excerpt }}</blockquote>
                <div class="rsv-meta rsv-card-end"><span>本地快照 · 来源未重新核验</span><a :href="card.source_url" target="_blank" rel="noopener noreferrer">查看原始出处 ↗</a></div>
              </article>
            </div>
          </section>
        </div>
        <section v-if="questions.length" class="rsv-questions" aria-labelledby="rsv-questions-heading" data-testid="research-questions">
          <h2 id="rsv-questions-heading">接下来要验证的问题</h2><p>把资料中的线索带进访谈和授权评论复核，不提前下结论。</p>
          <ol>
            <li v-for="question in questions" :key="question.text">
              <strong>{{ question.title }}</strong><p>{{ question.text }}</p>
              <p class="rsv-question-source">
                来源：
                <template v-if="question.links.length">
                  <a v-for="(url, index) in question.links" :key="url" :href="url" target="_blank" rel="noopener noreferrer">
                    原始出处{{ question.links.length > 1 ? ` ${index + 1}` : "" }} ↗
                  </a>
                </template>
                <template v-else>{{ question.source }}</template>
              </p>
            </li>
          </ol>
        </section>
      </div>
      <div v-else class="rsv-empty" data-testid="research-empty"><h2>没有匹配的本地资料</h2><p>这里只包含「旅行收纳包」的德国市场历史快照。可换用该关键词重试。</p></div>
    </div>
  </AppShell>
</template>

<style scoped>
.rsv { width: calc(100% - 88px); max-width: 1192px; margin-inline: auto; padding: 40px 16px 60px 0; font-size: 14px; line-height: 1.6; overflow-wrap: anywhere; }
.rsv :where(h1, h2, h3, p, blockquote, ol) { margin: 0; }
.rsv-hero { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 14px; }
.rsv-hero h1 { font-size: 28px; line-height: 1.32; letter-spacing: -.025em; }
.rsv-hero p { margin-top: 8px; color: var(--ink-faint); }
.rsv a { color: var(--accent-deep); text-underline-offset: 3px; }
.rsv a:hover { color: var(--accent); }
.rsv :is(button, a, input):focus-visible { outline-color: var(--accent); outline-offset: 3px; }
.rsv .rsv-primary { display: inline-flex; align-items: center; justify-content: center; min-height: 43px; padding: 5px 14px; border: 1px solid var(--accent); border-radius: 7px; background: var(--accent); color: var(--accent-ink); text-decoration: none; font: inherit; font-weight: 700; cursor: pointer; }
.rsv-primary:hover { filter: brightness(.92); }
.rsv-boundary { min-height: 108px; margin-top: 13px; padding: 18px 20px; border: 1px solid color-mix(in srgb, var(--accent) 21%, var(--panel)); border-left: 3px solid var(--accent); border-radius: 9px; background: color-mix(in srgb, var(--accent) 9%, var(--panel)); }
.rsv-boundary h2 { font-size: 17px; line-height: 1.4; }
.rsv-boundary p { margin-top: 4px; color: var(--ink-faint); }
.rsv-search { margin-top: 20px; }
.rsv-search h2 { font-size: 18px; line-height: 1.4; }
.rsv-search > p { margin-top: 6px; color: var(--ink-faint); }
.rsv-form { display: grid; grid-template-columns: minmax(0, 1fr) 139px; gap: 12px; max-width: 680px; margin-top: 8px; }
.rsv input { display: block; min-width: 0; width: 100%; height: 43px; padding: 0 13px; border: 1px solid var(--line); border-radius: 7px; background: var(--panel); color: var(--ink); font: inherit; }
.rsv input::placeholder { color: var(--ink-faint); }
.rsv-results { margin-top: 46px; }
.rsv-summary { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; padding-bottom: 12px; border-bottom: 1px solid var(--line); }
.rsv-summary span { color: var(--ink-faint); font-size: 13px; }
.rsv-columns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px 40px; }
.rsv-col-head { padding: 19px 0 13px; }
.rsv-col-head h2, .rsv-questions h2, .rsv-empty h2 { font-size: 19px; line-height: 1.4; }
.rsv-col-head p, .rsv-questions p, .rsv-empty p { margin-top: 4px; color: var(--ink-faint); }
.rsv-cards { display: grid; gap: 12px; }
.rsv-card, .rsv-questions, .rsv-empty { padding: 15px 17px; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
.rsv-meta { display: flex; flex-wrap: wrap; gap: 4px 9px; align-items: center; color: var(--ink-faint); font-size: 12px; font-variant-numeric: tabular-nums; }
.rsv-card-end { justify-content: space-between; margin-top: 9px; }
.rsv-card-end a { display: inline-flex; align-items: center; min-height: 42px; }
.rsv-badge { padding: 2px 6px; border-radius: 4px; background: color-mix(in srgb, var(--accent) 10%, var(--panel)); color: var(--accent-deep); font-weight: 700; }
.rsv-badge-reg { background: var(--c-info-tint); color: var(--c-info); }
.rsv-card h3 { margin-top: 8px; font-size: 16px; line-height: 1.5; }
.rsv-card blockquote { margin-top: 6px; color: var(--ink-faint); }
.rsv-questions { margin-top: 24px; }
.rsv-questions ol { margin-top: 10px; padding-left: 22px; }
.rsv-questions li { padding: 10px 0; border-top: 1px solid var(--line); }
.rsv-questions li::marker { color: var(--accent); font-weight: 700; }
.rsv-question-source a + a { margin-inline-start: var(--space-3); }
.rsv-empty { margin-top: 18px; }
.rsv-sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
@media (max-width: 760px) {
  .rsv { width: calc(100% - 32px); padding: 28px 0 34px; }
  .rsv-hero h1 { font-size: 25px; }
  .rsv-boundary { margin-top: 19px; padding: 13px 14px; }
  .rsv-form { grid-template-columns: minmax(0, 1fr) auto; gap: 8px; }
  .rsv-columns { grid-template-columns: minmax(0, 1fr); row-gap: 8px; }
}
</style>
