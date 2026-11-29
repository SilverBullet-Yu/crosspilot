<script setup lang="ts">
useHead({ title: "UI 组件库 · CrossPilot 2.0" })

const loadingDemo = ref(false)
const formError = ref("")
const formNote = ref("")

const colors = [
  { name: "页面背景", token: "--bg" },
  { name: "面板", token: "--panel" },
  { name: "品牌", token: "--accent" },
  { name: "支持 / 通过", token: "--c-ok" },
  { name: "反对 / 阻塞", token: "--c-bad" },
  { name: "不足 / 待处理", token: "--c-warn" },
  { name: "信息", token: "--c-info" },
  { name: "模拟示例", token: "--c-demo" },
  { name: "L1 一手反馈", token: "--l1" },
  { name: "L2 从业经验", token: "--l2" },
  { name: "L3 宏观语境", token: "--l3" },
  { name: "主文字", token: "--ink" },
]

const typeRows = [
  { label: "展示", token: "--text-display", size: "34–64", weight: "800", sample: "让判断，回到证据。", cls: "ui-type-display" },
  { label: "页面标题", token: "--text-page", size: "29", weight: "600", sample: "卖点验证工作台", cls: "ui-type-page" },
  { label: "区块标题", token: "--text-section", size: "21", weight: "600", sample: "下一步验证建议", cls: "ui-type-section" },
  { label: "卡片标题", token: "--text-card", size: "18", weight: "600", sample: "证据与计划", cls: "ui-type-card" },
  { label: "正文", token: "--text-body", size: "14", weight: "400", sample: "每条证据都保留原文、来源与判定边界。", cls: "ui-type-body" },
  { label: "辅助", token: "--text-caption", size: "12", weight: "400", sample: "来源、日期与样本量", cls: "ui-type-caption" },
  { label: "元信息", token: "--text-meta", size: "11", weight: "500", sample: "L1 · 2026-11-28 · n=30", cls: "ui-type-meta" },
]

const tags = [
  { tone: "neutral", label: "默认标签" },
  { tone: "info", label: "待验证" },
  { tone: "ok", label: "已通过" },
  { tone: "warn", label: "待处理" },
  { tone: "bad", label: "阻塞" },
  { tone: "demo", label: "模拟示例" },
] as const

const statuses = [
  { tone: "ok", label: "已有有限支持" },
  { tone: "bad", label: "多数反馈反对" },
  { tone: "warn", label: "证据不足" },
  { tone: "info", label: "12 张" },
] as const

const badges = [
  { tone: "l1", label: "L1 一手反馈" },
  { tone: "l2", label: "L2 二手转述" },
  { tone: "l3", label: "L3 宏观语境" },
  { tone: "manual", label: "人工复核" },
  { tone: "rule", label: "规则票" },
  { tone: "review", label: "建议复核" },
  { tone: "demo", label: "模拟示例" },
  { tone: "neutral", label: "de · 2026-11-28" },
] as const

function demonstrateLoading() {
  if (loadingDemo.value) return
  loadingDemo.value = true
  window.setTimeout(() => { loadingDemo.value = false }, 1200)
}

function validateDemo() {
  formError.value = formNote.value.trim() ? "" : "请填写复核说明；错误状态必须同时提供文字提示。"
}
</script>

<style scoped>
.ui-type-display { font-size: var(--text-display-mobile); line-height: var(--leading-display); letter-spacing: var(--tracking-display); font-weight: 800; }
.ui-type-page { font-size: var(--text-page); line-height: var(--leading-page); letter-spacing: var(--tracking-page); font-weight: 600; }
.ui-type-section { font-size: var(--text-section); line-height: var(--leading-section); letter-spacing: var(--tracking-section); font-weight: 600; }
.ui-type-card { font-size: var(--text-card); line-height: var(--leading-card); letter-spacing: var(--tracking-card); font-weight: 600; }
.ui-type-body { font-size: var(--text-body); line-height: var(--leading-body); }
.ui-type-caption { font-size: var(--text-caption); line-height: var(--leading-caption); }
.ui-type-meta { font-size: var(--text-meta); line-height: var(--leading-meta); font-weight: 500; }
</style>

<template>
  <AppShell crumb="UI 组件库">
    <div class="ui-page">
      <CpPageHeader
        eyebrow="CrossPilot Design System / v1"
        title="UI 组件库"
        description="集中查看颜色、字阶、间距、组件状态与使用边界。新增页面前先在这里复用；新增变体前先更新 DESIGN.md。"
      >
        <template #actions>
          <CpButton to="/workbench" variant="ghost" size="sm">返回工作台</CpButton>
        </template>
      </CpPageHeader>

      <section class="ui-hero" aria-labelledby="ui-principles-title">
        <p class="ui-section__no">01 / 基础原则</p>
        <h2 id="ui-principles-title" class="ui-hero__title">证据优先，组件克制，状态诚实。</h2>
        <p class="ui-hero__body">
          这套组件库不引入第三方 UI 框架。它把现有工作台的视觉语言收敛为可复用的 Cp 组件，同时保留 L1/L2/L3、四态判定、模拟示例和本地持久化的既有语义。
        </p>
        <div class="ui-hero__meta">
          <CpTag tone="info">Nuxt 4</CpTag>
          <CpTag tone="neutral">Vue 3</CpTag>
          <CpTag tone="neutral">CSS Tokens</CpTag>
          <CpTag tone="ok">零新增依赖</CpTag>
          <CpTag tone="demo">模拟内容仅用于组件演示</CpTag>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-color-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">02 / Color</p>
            <h2 id="ui-color-title" class="ui-section__title">颜色 tokens</h2>
          </div>
          <p class="ui-section__note">品牌绿只用于品牌与交互；判定色只用于判定；橙色只用于模拟示例。</p>
        </div>
        <div class="ui-swatches">
          <div v-for="color in colors" :key="color.token" class="ui-swatch">
            <div class="ui-swatch__color" :style="{ background: `var(${color.token})` }"></div>
            <div class="ui-swatch__body">
              <span class="ui-swatch__name">{{ color.name }}</span>
              <span class="ui-swatch__value num">{{ color.token }}</span>
            </div>
          </div>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-type-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">03 / Typography</p>
            <h2 id="ui-type-title" class="ui-section__title">字阶与字重</h2>
          </div>
          <p class="ui-section__note">新组件使用 400 / 500 / 600 / 700 / 800；数字统一 tabular-nums。</p>
        </div>
        <CpPanel padding="lg">
          <div v-for="row in typeRows" :key="row.token" class="ui-type-row">
            <div class="ui-type-row__meta">
              <div>{{ row.label }}</div>
              <div class="num">{{ row.token }}</div>
            </div>
            <div class="ui-type-row__sample" :class="row.cls">{{ row.sample }}</div>
            <div class="ui-type-row__meta num">{{ row.size }}px / {{ row.weight }}</div>
          </div>
        </CpPanel>
      </section>

      <section class="ui-section" aria-labelledby="ui-button-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">04 / Actions</p>
            <h2 id="ui-button-title" class="ui-section__title">按钮与状态</h2>
          </div>
          <p class="ui-section__note">主按钮每个区域最多一个；loading 保留原文；disabled 不触发点击。</p>
        </div>
        <div class="ui-grid">
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">Variants & sizes</p>
            <div class="ui-row">
              <CpButton>主按钮</CpButton>
              <CpButton variant="ghost">次按钮</CpButton>
              <CpButton size="sm">小主按钮</CpButton>
              <CpButton variant="ghost" size="sm">小次按钮</CpButton>
            </div>
          </CpPanel>
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">Interaction states</p>
            <div class="ui-row">
              <CpButton :loading="loadingDemo" @click="demonstrateLoading">保存复核</CpButton>
              <CpButton disabled>禁用按钮</CpButton>
              <CpButton to="/workbench" variant="ghost">链接按钮</CpButton>
            </div>
            <p class="ui-demo__label">点击“保存复核”查看 loading；键盘 Tab 可查看 focus-visible。</p>
          </CpPanel>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-badge-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">05 / Status</p>
            <h2 id="ui-badge-title" class="ui-section__title">标签、状态与徽标</h2>
          </div>
          <p class="ui-section__note">Tag 表达短语义，StatusPill 表达判定/确认，Badge 表达证据元信息。</p>
        </div>
        <div class="ui-grid ui-grid--three">
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">CpTag</p>
            <div class="ui-row">
              <CpTag v-for="tag in tags" :key="tag.tone" :tone="tag.tone">{{ tag.label }}</CpTag>
            </div>
          </CpPanel>
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">CpStatusPill</p>
            <div class="ui-row">
              <CpStatusPill v-for="status in statuses" :key="status.tone" :tone="status.tone" numeric>{{ status.label }}</CpStatusPill>
            </div>
          </CpPanel>
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">CpBadge</p>
            <div class="ui-row">
              <CpBadge v-for="badge in badges" :key="badge.tone" :tone="badge.tone">{{ badge.label }}</CpBadge>
            </div>
          </CpPanel>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-form-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">06 / Forms</p>
            <h2 id="ui-form-title" class="ui-section__title">表单字段</h2>
          </div>
          <p class="ui-section__note">字段标签、提示与错误都由 CpField 管理；错误不能只靠红框表达。</p>
        </div>
        <div class="ui-grid">
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">Default / hint / disabled</p>
            <CpField label="卖点标题" hint="使用可被消费者反馈检验的具体表述。" #default="{ inputId, 'described-by': describedBy, invalid, required }">
              <input :id="inputId" :aria-describedby="describedBy" :aria-invalid="invalid" :aria-required="required" value="隔层越多越好" />
            </CpField>
            <CpField label="只读字段" #default="{ inputId, 'described-by': describedBy, invalid, required }">
              <input :id="inputId" :aria-describedby="describedBy" :aria-invalid="invalid" :aria-required="required" value="claim_id: capacity" readonly />
            </CpField>
            <CpField label="禁用字段" #default="{ inputId, 'described-by': describedBy, invalid, required }">
              <input :id="inputId" :aria-describedby="describedBy" :aria-invalid="invalid" :aria-required="required" value="授权范围不可修改" disabled />
            </CpField>
          </CpPanel>
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">Required / invalid</p>
            <CpField label="复核说明" required :error="formError || undefined" hint="说明为什么支持、反对、不相关或未归属。" #default="{ inputId, 'described-by': describedBy, invalid, required }">
              <input :id="inputId" v-model="formNote" :aria-describedby="describedBy" :aria-invalid="invalid" :aria-required="required" placeholder="输入复核说明" />
            </CpField>
            <div class="ui-row">
              <CpButton size="sm" @click="validateDemo">校验示例</CpButton>
              <CpButton variant="ghost" size="sm" @click="formError = ''; formNote = ''">重置</CpButton>
            </div>
          </CpPanel>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-feedback-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">07 / Feedback</p>
            <h2 id="ui-feedback-title" class="ui-section__title">提示与空状态</h2>
          </div>
          <p class="ui-section__note">重要提示使用 status，错误使用 alert；空状态必须解释原因与下一步。</p>
        </div>
        <div class="ui-grid">
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">CpNotice</p>
            <CpNotice title="信息">L2 只用于生成待验证问题，不参与偏好判定。</CpNotice>
            <CpNotice tone="warning" title="证据不足">当前没有满足门禁的德国 L1 样本。</CpNotice>
            <CpNotice tone="danger" title="契约错误" role="alert">证据卡缺少来源链接，已拒绝渲染。</CpNotice>
            <CpNotice tone="success" title="复核完成">人工说明已填写，可以导出复核 JSON。</CpNotice>
            <CpNotice tone="demo" title="模拟示例">此内容仅用于组件展示，不是真实消费者反馈。</CpNotice>
          </CpPanel>
          <CpPanel class="ui-demo">
            <p class="ui-demo__label">CpEmptyState</p>
            <CpEmptyState title="当前筛选下没有评论" description="调整卖点或关键词筛选；不要用演示评论填充真实复核队列。">
              <template #actions><CpButton variant="ghost" size="sm">清除筛选</CpButton></template>
            </CpEmptyState>
            <CpEmptyState tone="warning" title="缺少有效数据" description="去重后有极性样本低于 30，先补充授权 L1 或启动访谈。" />
            <CpEmptyState tone="danger" title="审计数据损坏" description="请检查 L1 快照或轮次归档，不要继续标记完成。" />
          </CpPanel>
        </div>
      </section>

      <section class="ui-section" aria-labelledby="ui-rules-title">
        <div class="ui-section__head">
          <div>
            <p class="ui-section__no">08 / Guardrails</p>
            <h2 id="ui-rules-title" class="ui-section__title">不能擅自加</h2>
          </div>
          <p class="ui-section__note">完整规范见 apps/web/DESIGN.md；以下是页面开发最短检查单。</p>
        </div>
        <CpPanel padding="lg">
          <ol class="ui-rules">
            <li>不新增证据层级、判定状态、样本门禁或统计公式。</li>
            <li>不把 fixtures、模拟评论或测试通过展示成真实案例完成。</li>
            <li>不隐藏原文、来源、语言、日期、层级、样本量和推断边界。</li>
            <li>不新增品牌色、渐变、阴影、字体、图标库或第三方 UI 框架。</li>
            <li>不在页面里复制一次性按钮、徽标、提示框和表单样式。</li>
            <li>不新增账户、计费、服务端项目、社交分享等未确认业务入口。</li>
            <li>不鼓励填写评论者姓名、邮箱、电话或地址。</li>
            <li>新增组件必须同步 DESIGN.md、/ui 示例和 SSR 冒烟断言。</li>
          </ol>
        </CpPanel>
      </section>
    </div>
  </AppShell>
</template>
