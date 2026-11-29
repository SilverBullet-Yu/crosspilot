// Nuxt 配置 —— CrossPilot 2.0 工作台式多页应用（产品概览 / 卖点验证工作台 / 历史验证项目）
// 数据来源由环境变量 NUXT_PUBLIC_API_BASE 决定（自动注入 runtimeConfig.public.apiBase）：
//   - 取值为空或 "fixtures" → 读 apps/web/fixtures/ 本地夹具（三个场景各一份，后端不可用时仍可演示）
//   - 取值为 URL（如 http://localhost:8000）→ 调真实 FastAPI：GET /api/evidence 与 /api/evidence/demo
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: false },
  app: {
    head: {
      htmlAttrs: { lang: 'zh-CN' },
      meta: [{
        name: 'description',
        content: 'CrossPilot 帮助准备进入德国市场的消费品牌，用可追溯消费者证据验证卖点假设，并生成访谈、原型测试与 A/B 文案计划。',
      }],
      // 在首屏样式前恢复主题，避免刷新时闪现另一套皮肤。
      script: [{
        innerHTML: `try{var q=new URLSearchParams(location.search).get("theme"),t=(q==="day"||q==="night")?q:localStorage.getItem("crosspilot-theme");if(t!=="day"&&t!=="night")t=matchMedia("(prefers-color-scheme: dark)").matches?"night":"day";document.documentElement.dataset.theme=t}catch{document.documentElement.dataset.theme="day"}`,
      }],
    },
  },
  // 手写全局 CSS：不引入任何第三方 UI 组件库（依赖最小化约束）
  css: ['~/assets/css/main.css', '~/assets/css/ui.css'],
  components: [
    { path: '~/components', pathPrefix: true },
    { path: '~/components/ui', pathPrefix: false },
  ],
  runtimeConfig: {
    public: {
      // 默认走本地 fixtures；接入真实 API 时设 NUXT_PUBLIC_API_BASE=http://localhost:8000
      apiBase: 'fixtures',
    },
  },
})
