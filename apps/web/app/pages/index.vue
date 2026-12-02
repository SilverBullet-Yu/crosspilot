<script setup lang="ts">
// 兼容旧深链：/?scenario=x 直达原工作台，保留查询参数。
import { decideFromVotes, DECISION_LABEL } from "../utils/evidence-envelope"

const route = useRoute()

if (route.query.scenario) {
  await navigateTo({ path: "/workbench", query: route.query }, { replace: true })
}

useHead({ title: "产品概览 · CrossPilot 2.0" })

// 首页预览只展示模拟资料，不参与工作台的证据判定。
const EXAMPLES = [
  {
    id: "capacity",
    title: "容量越大越好",
    label: "有一定证据支持",
    optionTone: "support",
    verdictTone: "support",
    thesis: "消费者需要装得下，也需要拿得动。",
    quotes: [
      { tone: "support", label: "支持", zh: "周末出行需要的东西都能装下，也不会占满整个行李箱。", en: "Everything I need for a weekend fits without taking up the whole suitcase." },
      { tone: "support", label: "支持", zh: "我喜欢多一点空间，前提是包仍然轻便、容易装进行李箱。", en: "I like a little more space as long as it stays light and fits in my suitcase." },
    ],
    next: "先问清楚包要放在哪里",
    actions: ["分别记录周末旅行与随身登机场景。", "对照不同箱包尺寸下的可用空间。"],
  },
  {
    id: "dividers",
    title: "隔层越多越好",
    label: "证据冲突",
    optionTone: "caution",
    verdictTone: "conflict",
    thesis: "有人喜欢分区，也有人只想快速取物。",
    quotes: [
      { tone: "support", label: "支持", zh: "独立口袋让我能把线材和洗漱用品分开，找东西很方便。", en: "Separate pockets let me keep cables apart from toiletries, so everything is easy to find." },
      { tone: "oppose", label: "反对", zh: "小隔层太多了。我更希望有一个开放的大空间来装体积较大的物品。", en: "Too many small compartments. I'd rather have one open space for bulkier items." },
    ],
    next: "先弄清分区在什么场景下有用",
    actions: ["区分要收纳零碎物品与大件的使用者。", "对比分区款和大开口款的取物体验。"],
  },
  {
    id: "price",
    title: "价格越便宜越有吸引力",
    label: "证据不足",
    optionTone: undefined,
    verdictTone: "caution",
    thesis: "缺少价格对照，当前无法判断。",
    quotes: [],
    gap: "没有价格对照、竞品价格或支付意愿数据。",
    next: "先补证据，再做判断。",
    actions: ["记录同渠道的同类商品价格。", "收集支付意愿与品质判断理由。"],
  },
] as const

const selected = ref<number>(1)
const example = computed(() => EXAMPLES[selected.value]!)
const counterexample = EXAMPLES[1].quotes[1]
const demoLink = "/workspace?demo=1"

const SOURCE_LAYERS = [
  { code: "L1", title: "一手消费者反馈", body: "消费者对商品的直接评价，是偏好判定的核心证据。", tag: "可判定", cls: "source--l1" },
  { code: "L2", title: "从业经验与转述", body: "帮助发现问题与补充语境，不直接证明海外偏好。", tag: "待验证", cls: "source--l2" },
  { code: "L3", title: "宏观与监管背景", body: "解释市场、贸易与监管环境，不代表个体购买动机。", tag: "背景", cls: "source--l3" },
  { code: "M", title: "演示数据", body: "用于体验流程的模拟回填，始终带明确标识。", tag: "Mock", cls: "source--demo" },
]

/**
 * 「样本量 → 判定」演示器：滑块跑工作台同款判定公式（decideFromVotes）。
 * 初始 30/21 = limited 场景同款边界（下界 0.521 刚过决定线）；三个预设按钮
 * 为 test_decision.py 同款真实边界用例。
 */
const demoN = ref(30)
const demoK = ref(21)

watch(demoN, (n) => {
  if (demoK.value > n) demoK.value = n
})

const demo = computed(() => decideFromVotes(demoK.value, demoN.value - demoK.value))

const demoLabel = computed(() => DECISION_LABEL[demo.value.state])

const DEMO_TONE: Record<string, "ok" | "bad" | "warn"> = {
  supported: "ok",
  conflicting: "bad",
  refuted: "bad",
  insufficient: "warn",
}
const demoTone = computed(() => DEMO_TONE[demo.value.state])

const demoNote = computed(() => {
  const n = demoN.value
  const k = demoK.value
  if (demo.value.state === "insufficient" && n < 30) {
    return `去重后有极性样本 ${n} 低于门禁 30，按口径强制 insufficient；补样至 30 后决定线为份额 ≥68%`
  }
  const s = demo.value.supportInterval
  if (!s) return "无决定性多数且区间不重叠——缺少有效数据"
  const fmt = (v: number) => v.toFixed(2)
  if (demo.value.state === "supported") {
    return `支持份额 ${fmt(k / n)} · 95% 下界 ${fmt(s.lo)} 刚过决定线（n=30 时需份额 ≥68% 才判决定性多数）`
  }
  if (demo.value.state === "refuted") {
    return `反对份额 ${fmt((n - k) / n)} · 95% 下界 ${fmt(demo.value.opposeInterval!.lo)} 过决定线——决定性多数反对`
  }
  return `支持下界 ${fmt(s.lo)} 与反支持下界 ${fmt(demo.value.opposeInterval!.lo)} 的区间重叠——95% 置信下难分高下`
})

/** 真实边界用例预设（与后端 test_decision.py 用例一致） */
const DEMO_PRESETS = [
  { n: 30, k: 15, label: "15 : 15 → 样本内存在分歧" },
  { n: 30, k: 21, label: "21 : 9 → 已有有限支持" },
  { n: 30, k: 9, label: "9 : 21 → 多数反馈反对" },
]
function applyPreset(p: { n: number; k: number }) {
  demoN.value = p.n
  demoK.value = p.k
}

/** FAQ（内容 = 演示说明 8.5 高频质疑预案，口径一致、零编造） */
const FAQS = [
  {
    q: "拿不到德国消费者一手反馈，你们给什么？",
    a: "不辩解，把问题本身亮出来。「缺少有效数据」是系统的诚实输出：每个假设下都给出该核实什么（应核实方向 + 待验证问题），而不是编一段结论。L1 获取路径（品牌授权导出）已在方案中，是下一轮接入的第一优先级。",
  },
  {
    q: "「证据不足」是拍脑袋吗？",
    a: "不是——是公式。门禁（去重后有极性样本 n≥30）+ Wilson 95% 区间（决定线：n=30 时份额 ≥68% 才判决定性多数）+ 区间重叠判冲突。判定依据在工作台横幅逐项可读，判定演示器跑的就是同一条公式，边界用例写入测试。",
  },
  {
    q: "为什么不训练一个模型来下结论？",
    a: "全链路零训练是设计选择。不训练 = 可审计（每条证据带规则命中与区间）、可复现（无随机种子波动）、不受一手标注稀缺制约、部署零 GPU；LLM 只做零样本立场抽取备胎，属推理不属训练。含拟合成分的方案被显式排除。",
  },
  {
    q: "数据从哪来，会爬知乎吗？",
    a: "不建全文库。知乎侧只做检索 + 摘录引用（≤300 字符、作者匿名化、PII 剔除）+ 链接回源；监管与贸易语境来自 Safety Gate / Eurostat / Comext 等官方公开数据，逐源许可入档。重复评论不虚增一致性——去重先于计数，同簇只计 1 条。",
  },
]
</script>

<template>
  <AppShell crumb="产品概览">
    <div class="cp-home">
      <div class="cp-home-wrap">
        <section class="cp-home-hero" aria-labelledby="cp-home-title">
          <h1 class="cp-home-title" id="cp-home-title"><span>你的出海卖点，</span><span class="cp-home-title-line"><b>先听听</b>消费者怎么说。</span></h1>
          <div class="cp-home-intro">
            <p class="cp-home-lead">从知乎的一条讨论出发，对照海外消费者的原话。</p>
            <p class="cp-home-lead">哪些有依据，哪些还要问清楚，带着发现回知乎继续聊。</p>
            <div class="cp-home-actions">
              <NuxtLink class="cp-home-button cp-home-button--primary" to="/zhihu">从知乎讨论开始 <span aria-hidden="true">→</span></NuxtLink>
              <NuxtLink class="cp-home-button" :to="demoLink">查看演示案例</NuxtLink>
            </div>
            <p class="cp-home-note">模拟案例可直接体验 · 无需登录</p>
          </div>
        </section>
        <section class="cp-home-preview" id="cp-home-preview" data-testid="home-demo" aria-labelledby="cp-home-preview-heading">
          <div class="cp-home-preview-head">
            <h2 id="cp-home-preview-heading">旅行收纳包 · 卖点验证</h2>
            <div class="cp-home-pills"><span class="cp-home-pill">交互预览 · 模拟示例</span></div>
            <NuxtLink class="cp-home-text-link" :to="demoLink">打开工作台 <span aria-hidden="true">↗</span></NuxtLink>
          </div>
          <div class="cp-home-preview-body">
            <div class="cp-home-tabs">
              <h3 class="cp-home-panel-title" id="cp-home-hypotheses">卖点假设</h3>
              <div class="cp-home-tab-list" role="group" aria-labelledby="cp-home-hypotheses">
                <button
                  v-for="(item, index) in EXAMPLES"
                  :key="item.id"
                  class="cp-home-tab"
                  type="button"
                  aria-controls="cp-home-example"
                  :aria-pressed="selected === index"
                  @click="selected = index"
                >
                  <span class="cp-home-tab-number" aria-hidden="true">0{{ index + 1 }}</span>
                  <span>{{ item.title }}<small class="cp-home-pill" :data-tone="item.optionTone">{{ item.label }}</small></span>
                </button>
              </div>
            </div>
            <div class="cp-home-example" id="cp-home-example" aria-live="polite">
              <div class="cp-home-evidence">
                <div class="cp-home-verdict">
                  <h3 class="cp-home-panel-title">证据对照</h3>
                  <span class="cp-home-pill" :data-tone="example.verdictTone">{{ example.label }}</span>
                </div>
                <p class="cp-home-thesis">{{ example.thesis }}</p>
                <div v-if="example.quotes.length" class="cp-home-quotes">
                  <blockquote v-for="quote in example.quotes" :key="quote.en" class="cp-home-quote">
                    <span class="cp-home-pill" :data-tone="quote.tone">{{ quote.label }}</span>
                    <CpBadge class="cp-home-mock-badge" tone="demo">模拟示例</CpBadge>
                    <p>“{{ quote.zh }}”</p>
                    <p class="cp-home-quote-en" lang="en">“{{ quote.en }}”</p>
                  </blockquote>
                </div>
                <p v-if="'gap' in example" class="cp-home-boundary">{{ example.gap }}</p>
                <p class="cp-home-boundary">以上为模拟评论，不能据此判断整体市场偏好。</p>
              </div>
              <aside class="cp-home-next">
                <h3 class="cp-home-panel-title">下一步验证</h3>
                <h4>{{ example.next }}</h4>
                <ol><li v-for="action in example.actions" :key="action">{{ action }}</li></ol>
                <NuxtLink class="cp-home-text-link" :to="demoLink">查看完整案例 <span aria-hidden="true">→</span></NuxtLink>
              </aside>
            </div>
          </div>
        </section>
      </div>
      <section class="cp-home-band" aria-labelledby="cp-home-method-heading">
        <div class="cp-home-wrap">
          <p class="cp-home-kicker">四步验证</p>
          <h2 class="cp-home-section-title" id="cp-home-method-heading">从一个假设，走向有依据的下一步。</h2>
          <ol class="cp-home-steps">
            <li><span class="cp-home-step-no" aria-hidden="true">01</span><h3>提出卖点假设</h3><p>把知乎讨论里的一个观点，写成可验证的问题。</p></li>
            <li><span class="cp-home-step-no" aria-hidden="true">02</span><h3>对照消费者原话</h3><p>把支持和反对的反馈放在一起，保留各自的使用情境。</p></li>
            <li><span class="cp-home-step-no" aria-hidden="true">03</span><h3>找出分歧和缺口</h3><p>区分已经看到的线索、说法相反的地方与还缺的证据。</p></li>
            <li><span class="cp-home-step-no" aria-hidden="true">04</span><h3>启动下一轮验证</h3><p>把结论边界和具体问题带回知乎，继续找反例和反馈。</p></li>
          </ol>
        </div>
      </section>
      <section class="cp-home-proof cp-home-wrap" aria-labelledby="cp-home-proof-heading">
        <p class="cp-home-kicker">原文与判断</p>
        <h2 class="cp-home-section-title" id="cp-home-proof-heading">好的判断，经得起回看原文。</h2>
        <p class="cp-home-section-copy">一句评论可以提示一个使用场景，但不能替整个市场作答。</p>
        <div class="cp-home-pair">
          <article class="cp-home-mock-proof">
            <h3>消费者怎么说</h3>
            <CpBadge class="cp-home-mock-badge" tone="demo">模拟示例</CpBadge>
            <blockquote>“{{ counterexample.zh }}”</blockquote>
            <p class="cp-home-quote-en" lang="en">“{{ counterexample.en }}”</p>
          </article>
          <article><h3>这句话能说明什么</h3><p>至少在装较大物品时，隔层越多不一定越便利。这条反馈不能说明大多数人不喜欢分区。</p></article>
        </div>
        <ul class="cp-home-points">
          <li><h3>原文与判断分开</h3><p>保留原文和译文，看得见判断从哪里来。</p></li>
          <li><h3>支持和反对一起看</h3><p>不只摘录顺耳的反馈，也保留冲突和例外。</p></li>
          <li><h3>证据不足，就把问题说清楚</h3><p>标明哪些还不知道，以及下一轮该核实什么。</p></li>
        </ul>
      </section>
      <section class="cp-home-cta cp-home-wrap" aria-labelledby="cp-home-cta-heading">
        <div class="cp-home-cta-inner">
          <div><h2 class="cp-home-section-title" id="cp-home-cta-heading">下一个出海卖点，先验证。</h2><p class="cp-home-section-copy">从讨论里选一个假设，看看消费者的原话能回答什么。</p></div>
          <div class="cp-home-actions">
            <NuxtLink class="cp-home-button cp-home-button--primary" to="/zhihu">从知乎选一个观点 <span aria-hidden="true">→</span></NuxtLink>
            <NuxtLink class="cp-home-button" :to="demoLink">打开演示案例</NuxtLink>
          </div>
        </div>
      </section>
      <section class="cp-home-extra cp-home-wrap" aria-labelledby="cp-home-extra-heading">
        <p class="cp-home-kicker">扩展说明</p>
        <h2 class="cp-home-section-title" id="cp-home-extra-heading">你的出海卖点，真的符合海外用户需求吗？</h2>
        <p class="cp-home-section-copy">样本分歧不等于市场结论。了解证据来源和判定口径，再带着问题进入工作台。</p>
        <div class="cp-home-actions">
          <NuxtLink class="cp-home-button" to="/workbench">开始验证 <span aria-hidden="true">→</span></NuxtLink>
        </div>
        <div class="cp-home-disclosures">
          <details class="cp-home-disclosure">
            <summary>证据来源与分层：不是所有证据，都有同等发言权。</summary>
            <p class="cp-home-section-copy">L1 负责判断，L2 提出问题，L3 补充背景，Mock 只用于演示。</p>
            <div class="source-grid">
              <article v-for="source in SOURCE_LAYERS" :key="source.code" class="source-card" :class="source.cls">
                <strong class="source-card__code num">{{ source.code }}</strong>
                <span class="source-card__tag">{{ source.tag }}</span>
                <h3>{{ source.title }}</h3>
                <p>{{ source.body }}</p>
              </article>
            </div>
          </details>
          <details class="cp-home-disclosure calc">
            <summary>判定不是拍脑袋，证据必须过门禁。</summary>
            <p class="cp-home-section-copy">拖动滑块，看样本量与支持票数如何改变判定。演示器使用与工作台相同的 Wilson 95% 区间与门禁公式。</p>
            <CpTag tone="demo">模拟示例 · 公式为产品真实口径</CpTag>
            <div class="calc__card">
              <div class="calc__controls">
                <div class="ctl">
                  <div class="ctl__labelrow">
                    <span class="ctl__name">样本量 n（去重后有极性样本）</span>
                    <span class="ctl__value num">{{ demoN }}</span>
                  </div>
                  <input v-model.number="demoN" type="range" min="10" max="60" step="1" aria-label="样本量">
                  <p class="ctl__hint">门禁：n ≥ 30 才进入区间判定，否则直接判「缺少有效数据」</p>
                </div>
                <div class="ctl">
                  <div class="ctl__labelrow">
                    <span class="ctl__name">支持票 k（其中支持样本数）</span>
                    <span class="ctl__value num">{{ demoK }}</span>
                  </div>
                  <input v-model.number="demoK" type="range" min="0" :max="demoN" step="1" aria-label="支持票数">
                  <p class="ctl__hint">决定线：支持份额 95% 区间下界 &gt; 0.5 → 判「已有有限支持」</p>
                </div>
                <div class="calc__presets">
                  <button
                    v-for="p in DEMO_PRESETS"
                    :key="p.label"
                    type="button"
                    class="preset"
                    @click="applyPreset(p)"
                  >
                    边界用例 <span class="num">{{ p.label }}</span>
                  </button>
                </div>
              </div>

              <div class="calc__out">
                <div class="calc__verdict">
                  <CpTag :tone="demoTone">{{ demoLabel }}</CpTag>
                  <span class="calc__verdict-label">{{ demoLabel }}</span>
                </div>
                <IntervalGauge
                  variant="plain"
                  :lo-s="demo.supportInterval?.lo ?? null"
                  :hi-s="demo.supportInterval?.hi ?? null"
                  :lo-o="demo.opposeInterval?.lo ?? null"
                  :hi-o="demo.opposeInterval?.hi ?? null"
                  :share-s="demoN > 0 ? demoK / demoN : null"
                  :share-o="demoN > 0 ? (demoN - demoK) / demoN : null"
                />
                <p class="calc__note num">{{ demoNote }}</p>
              </div>
            </div>
          </details>
          <details class="cp-home-disclosure">
            <summary>高频疑问，直接回答。</summary>
            <div class="faq__list">
              <details v-for="(f, i) in FAQS" :key="i" class="faq__item">
                <summary>
                  <span class="faq__qno num">{{ String(i + 1).padStart(2, "0") }}</span>
                  {{ f.q }}
                  <span class="faq__mark" aria-hidden="true"></span>
                </summary>
                <p class="faq__body">{{ f.a }}</p>
              </details>
            </div>
          </details>
        </div>
      </section>
      <footer class="cp-home-footer cp-home-wrap">
        <span>当前为演示模式 · 固定案例：非电器旅行收纳包 → 德国市场 → 详情页首屏卖点验证</span>
        <span>演示构建 · fixtures 数据</span>
      </footer>
    </div>
  </AppShell>
</template>

<style scoped>
.cp-home {
  --cp-home-white: light-dark(#fff, #151714);
  --cp-home-bg: light-dark(#f4f6f7, #1b1f1c);
  --cp-home-line: light-dark(#e5e8ed, #343b33);
  --cp-home-ink: light-dark(#202731, #edf0ec);
  --cp-home-muted: light-dark(#586b7c, #afbec4);
  --cp-home-teal: light-dark(#087f7b, #83c8bb);
  --cp-home-tint: light-dark(#edf7f6, #23352e);
  --cp-home-tint-line: light-dark(#c6e3df, #35564a);
  --cp-home-support: light-dark(#286747, #a5dbc0);
  --cp-home-oppose: light-dark(#984343, #f2a8a8);
  --cp-home-caution: light-dark(#815720, #ecbd7b);
  --cp-home-filled-ink: light-dark(#fff, #112721);
  --cp-home-support-bg: light-dark(#e9f4ed, #22382d);
  --cp-home-oppose-bg: light-dark(#faeded, #3c2728);
  --cp-home-caution-bg: light-dark(#fbf2e4, #392d21);
  background: var(--cp-home-white);
  color: var(--cp-home-ink);
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 14px;
  line-height: 1.6;
  overflow-wrap: anywhere;
  letter-spacing: normal;
}
.cp-home :where(h1, h2, h3, h4, p, blockquote, ol, ul) { margin: 0; }
.cp-home-wrap { max-width: 1280px; margin-inline: auto; padding-inline: 36px; }
.cp-home-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.58fr) minmax(0, 1fr);
  min-height: 330px;
  gap: 32px;
  padding-block: 67px 62px;
}
.cp-home-title {
  align-self: end;
  font-size: clamp(35px, 3.83vw, 49px);
  line-height: 1.12;
  letter-spacing: -.045em;
  font-weight: 800;
}
.cp-home-title span { display: block; }
.cp-home-title span + span { color: var(--cp-home-teal); }
.cp-home-intro { align-self: start; }
.cp-home-lead { color: var(--cp-home-muted); font-size: 17px; line-height: 1.7; }
.cp-home-lead + .cp-home-lead { margin-top: 5px; }
.cp-home-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }
.cp-home-button {
  display: inline-flex;
  min-height: 42px;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 7px 15px;
  border: 1px solid var(--cp-home-line);
  border-radius: 7px;
  background: var(--cp-home-white);
  color: var(--cp-home-ink);
  font-weight: 700;
  text-decoration: none;
}
.cp-home-button:hover { background: var(--cp-home-bg); border-color: var(--cp-home-teal); }
.cp-home-button--primary { background: var(--cp-home-teal); border-color: var(--cp-home-teal); color: var(--cp-home-filled-ink); }
.cp-home-button--primary:hover { background: light-dark(#066e6a, #a2ded3); }
.cp-home :is(a, button):focus-visible { outline: 2px solid var(--cp-home-teal); outline-offset: 2px; }
.cp-home-note { margin-top: 10px; color: var(--cp-home-muted); font-size: 12px; }
.cp-home-preview {
  border: 1px solid var(--cp-home-line);
  border-radius: 12px;
  background: var(--cp-home-white);
  box-shadow: 0 12px 35px rgba(32, 39, 49, .05);
}
.cp-home-preview-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  min-height: 50px;
  padding: 8px 17px;
  border-bottom: 1px solid var(--cp-home-line);
  border-radius: 11px 11px 0 0;
  background: var(--cp-home-bg);
}
.cp-home-preview-head h2 { font-size: 15px; font-weight: 700; }
.cp-home-pills { display: flex; gap: 5px; flex-wrap: wrap; }
.cp-home-pill {
  display: inline-block;
  width: fit-content;
  max-width: 100%;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--cp-home-bg);
  color: var(--cp-home-muted);
  font-size: 11px;
  font-weight: 700;
  line-height: 1.55;
}
.cp-home-preview-head .cp-home-pill { background: var(--cp-home-caution-bg); color: var(--cp-home-caution); }
.cp-home-preview-head .cp-home-pills { margin-inline: auto; }
.cp-home-text-link { color: var(--cp-home-teal); font-size: 13px; font-weight: 700; text-decoration: none; }
.cp-home-text-link:hover { text-decoration: underline; }
.cp-home-preview-body { display: grid; grid-template-columns: minmax(0, 20fr) minmax(0, 80fr); }
.cp-home-tabs { padding: 16px; border-right: 1px solid var(--cp-home-line); }
.cp-home-panel-title { margin-bottom: 10px; color: var(--cp-home-muted); font-size: 12px; font-weight: 700; }
.cp-home-tab-list { display: grid; gap: 8px; }
.cp-home-tab {
  display: grid;
  grid-template-columns: 1.4em minmax(0, 1fr);
  gap: 6px;
  align-items: center;
  min-height: 44px;
  padding: 8px 10px;
  border: 1px solid var(--cp-home-line);
  border-radius: 7px;
  background: var(--cp-home-white);
  color: var(--cp-home-ink);
  font: inherit;
  font-size: 13px;
  line-height: 1.4;
  text-align: left;
  cursor: pointer;
}
.cp-home-tab small { display: block; margin-top: 4px; padding-inline: 4px; }
.cp-home-tabs, .cp-home-next { background: var(--cp-home-bg); }
.cp-home-tab:hover { border-color: var(--cp-home-teal); }
.cp-home-tab[aria-pressed="true"] { border-color: var(--cp-home-tint-line); background: var(--cp-home-tint); color: var(--cp-home-teal); font-weight: 700; }
.cp-home-tab-number { color: var(--cp-home-muted); font-size: 11px; font-variant-numeric: tabular-nums; }
.cp-home-example { display: grid; grid-template-columns: minmax(0, 58fr) minmax(0, 22fr); min-width: 0; }
.cp-home-evidence, .cp-home-next { padding: 16px 18px 18px; min-width: 0; }
.cp-home-next { border-left: 1px solid var(--cp-home-line); }
.cp-home-verdict { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 4px 8px; margin-bottom: 14px; }
.cp-home-verdict .cp-home-panel-title { margin-bottom: 0; }
.cp-home-pill[data-tone="conflict"], .cp-home-pill[data-tone="oppose"] { background: var(--cp-home-oppose-bg); color: var(--cp-home-oppose); }
.cp-home-pill[data-tone="support"] { background: var(--cp-home-support-bg); color: var(--cp-home-support); }
.cp-home-pill[data-tone="caution"] { background: var(--cp-home-caution-bg); color: var(--cp-home-caution); }
.cp-home-thesis { font-size: 23px; font-weight: 700; line-height: 1.45; }
.cp-home-quotes { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 14px; margin-top: 20px; }
.cp-home-quote { margin: 0; padding: 8px 12px 12px 0; min-width: 0; }
.cp-home-quote + .cp-home-quote { border-left: 1px solid var(--cp-home-line); padding-left: 14px; }
.cp-home-quote, .cp-home-pair .cp-home-mock-proof { position: relative; padding-block-start: var(--space-8); }
.cp-home-mock-badge {
  position: absolute;
  inset-block-start: var(--space-1);
  inset-inline-end: var(--space-2);
  background-image: repeating-linear-gradient(
    45deg, transparent 0 4px, color-mix(in srgb, var(--c-demo) 18%, transparent) 4px 6px
  );
}
.cp-home-quote p { margin-top: 4px; font-size: 13px; line-height: 1.55; }
.cp-home-quote .cp-home-quote-en, .cp-home-boundary { color: var(--cp-home-muted); font-size: 12px; }
.cp-home-boundary { margin-top: 8px; }
.cp-home-next h4 { font-size: 14px; line-height: 1.5; }
.cp-home-next ol { display: grid; gap: 6px; padding-left: 1.4em; margin-top: 8px; color: var(--cp-home-muted); font-size: 13px; }
.cp-home-title-line b { color: var(--cp-home-ink); font-weight: inherit; }
.cp-home-next .cp-home-text-link { display: inline-block; margin-top: 12px; }
.cp-home-band { margin-top: 54px; padding-block: 52px; border-block: 1px solid var(--cp-home-line); background: var(--cp-home-bg); }
.cp-home-kicker { margin-bottom: 7px; color: var(--cp-home-teal); font-size: 12px; font-weight: 700; letter-spacing: .06em; }
.cp-home-section-title { font-size: clamp(26px, 3vw, 38px); font-weight: 800; letter-spacing: -.035em; line-height: 1.24; }
.cp-home-section-copy { margin-top: 10px; color: var(--cp-home-muted); font-size: 15px; }
.cp-home-steps, .cp-home-points { display: grid; gap: 12px; padding: 0; margin-top: 24px; list-style: none; }
.cp-home-steps { grid-template-columns: repeat(4, minmax(0, 1fr)); }
:is(.cp-home-steps, .cp-home-points) li { padding: 17px; border: 1px solid var(--cp-home-line); border-radius: 9px; background: var(--cp-home-white); }
:is(.cp-home-steps, .cp-home-points) h3 { font-size: 15px; font-weight: 700; }
:is(.cp-home-steps, .cp-home-points) p { margin-top: 4px; color: var(--cp-home-muted); font-size: 13px; }
.cp-home-step-no { display: block; margin-bottom: 9px; color: var(--cp-home-teal); font-size: 22px; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.cp-home-proof { padding-block: 56px; }
.cp-home-pair { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 22px; }
.cp-home-pair article { padding: 19px; border: 1px solid var(--cp-home-line); border-radius: 9px; background: var(--cp-home-bg); }
.cp-home-pair article + article { background: var(--cp-home-tint); border-color: var(--cp-home-tint-line); }
.cp-home-pair h3 { font-size: 14px; }
.cp-home-pair :is(p, blockquote) { margin-top: 7px; }
.cp-home-pair .cp-home-quote-en { color: var(--cp-home-muted); font-size: 12px; }
.cp-home-points { grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 12px; }
.cp-home-cta { padding-bottom: 56px; }
.cp-home-cta-inner { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; padding: 28px; border: 1px solid var(--cp-home-tint-line); border-radius: 12px; background: var(--cp-home-tint); }
.cp-home-cta .cp-home-actions { margin-top: 0; }
.cp-home-extra { padding-bottom: 32px; }
.cp-home-disclosures { display: grid; gap: 8px; margin-top: 24px; }
.cp-home-disclosure { padding: 12px 16px; border: 1px solid var(--cp-home-line); border-radius: 8px; }
.cp-home-disclosure > summary { font-size: 15px; font-weight: 700; cursor: pointer; }
.cp-home-disclosure > summary:hover { color: var(--cp-home-teal); }
.cp-home-disclosure .cp-home-section-copy { margin-bottom: 10px; }
.cp-home-disclosure .calc__card { margin-top: 12px; }
.cp-home-disclosure .faq__list { margin-top: 4px; }
.cp-home-disclosure .faq__body { margin: 0; }
.cp-home-footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 4px 12px;
  padding-block: 16px 24px;
  border-top: 1px solid var(--cp-home-line);
  color: var(--cp-home-muted);
  font-size: 12px;
}

@media (max-width: 900px) {
  .cp-home-wrap { padding-inline: 24px; }
  .cp-home-hero { min-height: 0; gap: 20px; padding-block: 56px 40px; }
  .cp-home-preview-body { grid-template-columns: minmax(0, 1fr); }
  .cp-home-tabs { border-right: 0; border-bottom: 1px solid var(--cp-home-line); }
  .cp-home-tab-list { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
  .cp-home-wrap { padding-inline: 16px; }
  .cp-home-hero { grid-template-columns: minmax(0, 1fr); gap: 18px; padding-block: 34px 25px; }
  .cp-home-title { font-size: clamp(27px, 8.35vw, 35px); }
  .cp-home-lead { font-size: 15px; }
  .cp-home-preview-head { padding-inline: 12px; column-gap: 9px; }
  .cp-home-tabs { padding: 12px; }
  .cp-home-tab-list { gap: 5px; }
  .cp-home-tab { grid-template-columns: minmax(0, 1fr); gap: 2px; padding: 5px 7px; font-size: 12px; }
  .cp-home-example, .cp-home-pair, .cp-home-points { grid-template-columns: minmax(0, 1fr); }
  .cp-home-evidence, .cp-home-next { padding: 13px 12px; }
  .cp-home-next { border-left: 0; border-top: 1px solid var(--cp-home-line); }
  .cp-home-quotes { grid-template-columns: minmax(0,1fr); }
  .cp-home-quote + .cp-home-quote { border-left: 0; border-top: 1px solid var(--cp-home-line); padding-left: 0; }
  .cp-home-band { margin-top: 32px; padding-block: 30px; }
  .cp-home-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cp-home-proof { padding-block: 32px; }
  .cp-home-cta { padding-bottom: 32px; }
  .cp-home-cta-inner { padding: 18px; }
}
</style>
