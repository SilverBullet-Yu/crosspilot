<script setup lang="ts">
/** 共享顶部导航与主题控制。 */
import ResearchGuide from "./ResearchGuide.vue"

const route = useRoute()
const router = useRouter()
const config = useRuntimeConfig()
const apiConfigured = computed(() => {
  const base = String(config.public.apiBase ?? "").trim()
  return Boolean(base) && base.toLowerCase() !== "fixtures"
})

defineProps<{ crumb: string }>()

const NAV = [
  { path: "/", label: "产品概览" },
  { path: "/zhihu", label: "知乎观点入口" },
  { path: "/workspace", label: "卖点验证工作台" },
  { path: "/research", label: "中文经验与监管资料" },
  { path: "/projects", label: "历史验证项目" },
] as const

const isWorkbench = computed(() => route.path === "/workbench" || route.path === "/workspace")
const guideOpen = ref(false)
const theme = ref<"day" | "night">("day")
const isActive = (path: string) => route.path === path ||
  (path === "/workspace" && isWorkbench.value) || (path === "/projects" && route.path === "/history")

onMounted(() => {
  let saved: string | null = null
  try {
    saved = localStorage.getItem("crosspilot-theme")
  } catch {
    saved = null
  }
  const requested = route.query.theme
  theme.value = requested === "day" || requested === "night"
    ? requested
    : saved === "day" || saved === "night"
      ? saved
      : window.matchMedia("(prefers-color-scheme: dark)").matches ? "night" : "day"
  document.documentElement.dataset.theme = theme.value
})

function toggleTheme() {
  theme.value = theme.value === "day" ? "night" : "day"
  document.documentElement.dataset.theme = theme.value
  try {
    localStorage.setItem("crosspilot-theme", theme.value)
  } catch {
    // Theme still applies for the current session when storage is unavailable.
  }
  void router.replace({ path: route.path, query: { ...route.query, theme: theme.value }, hash: route.hash })
}
const modeLabel = computed(() => {
  if (route.path === "/review") return "L1 复核 · 本机保存"
  if (route.path === "/ui") return "设计系统 · 组件库"
  if (isActive("/projects")) return "历史项目 · 本机记录"
  if (route.path === "/zhihu") return "知乎观点 · 本地摘录"
  if (route.path === "/research") return "历史资料 · 离线快照"
  if (!isWorkbench.value) return "演示模式 · Mock 数据"
  if (route.query.mode === "new") return "新项目 · 准备验证"
  const scenario = route.query.scenario ?? (route.query.demo === "1" ? "conflict" : "real")
  if (scenario === "conflict" || scenario === "limited") return "演示模式 · Mock 数据"
  if (!apiConfigured.value) return "真实快照 · 本地 fixtures"
  return "真实 API · 德国市场"
})
</script>

<template>
  <div class="shell shell--horizontal" :class="{ 'shell--workbench': isWorkbench }">
    <div class="shell__main">
      <header class="topbar">
        <div class="topbar__inner">
          <NuxtLink to="/" class="side__logo" title="产品概览">
            <svg class="side__logomark" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="1.8" />
              <path d="m15.9 8.1-2.3 5.5-5.5 2.3 2.3-5.5Z" fill="none" stroke="currentColor" stroke-width="1.6" />
            </svg>
            <span class="side__logotext">CrossPilot</span>
            <span class="side__logo-ver">2.0</span>
          </NuxtLink>
          <nav class="topbar__nav" aria-label="主导航">
            <NuxtLink
              v-for="item in NAV"
              :key="item.path"
              :to="item.path"
              :aria-current="isActive(item.path) ? 'page' : undefined"
            >{{ item.label }}</NuxtLink>
          </nav>
          <div class="topbar__right">
            <CpButton
              type="button"
              variant="ghost"
              size="sm"
              class="topbar__theme"
              :aria-label="theme === 'day' ? '日间，切换至夜间皮肤' : '夜间，切换至日间皮肤'"
              :title="theme === 'day' ? '切换至夜间皮肤' : '切换至日间皮肤'"
              @click="toggleTheme"
            >
              <svg v-if="theme === 'day'" viewBox="0 0 20 20" aria-hidden="true">
                <circle cx="10" cy="10" r="3.2" fill="none" stroke="currentColor" stroke-width="1.4" />
                <path d="M10 1.8v2M10 16.2v2M1.8 10h2M16.2 10h2M4.2 4.2l1.4 1.4M14.4 14.4l1.4 1.4M15.8 4.2l-1.4 1.4M5.6 14.4l-1.4 1.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
              </svg>
              <svg v-else viewBox="0 0 20 20" aria-hidden="true">
                <path d="M16.8 12.6A7.2 7.2 0 0 1 7.4 3.2a7.2 7.2 0 1 0 9.4 9.4Z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" />
              </svg>
              <span>{{ theme === "day" ? "日间" : "夜间" }}</span>
            </CpButton>
            <span class="modechip"><span class="modechip__dot" aria-hidden="true"></span>{{ modeLabel }}</span>
            <details class="topbar__tools" :key="route.path">
              <summary class="topbar__user" aria-label="工作空间工具">我</summary>
              <div class="topbar__tools-menu">
                <p>{{ crumb }}</p>
                <NuxtLink to="/review">L1 人工复核</NuxtLink>
                <NuxtLink to="/ui">UI 组件库</NuxtLink>
                <button type="button" @click="guideOpen = true">研究方法与规则</button>
              </div>
            </details>
          </div>
        </div>
      </header>
      <main class="appmain"><slot /></main>
    </div>
    <ResearchGuide :open="guideOpen" @close="guideOpen = false" />
  </div>
</template>
