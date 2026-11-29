import { readFile } from "node:fs/promises"
import { expect, test, type Page } from "@playwright/test"

async function ensureHydrated(page: Page) {
  await page.waitForFunction(() => {
    const app = document.querySelector("#__nuxt") as (Element & { __vue_app__?: unknown }) | null
    return Boolean(app?.__vue_app__)
  })
  const html = page.locator("html")
  const current = await html.getAttribute("data-theme")
  const next = current === "night" ? "day" : "night"
  await page.getByRole("button", {
    name: current === "day" ? "日间，切换至夜间皮肤" : "夜间，切换至日间皮肤",
  }).click()
  await expect(html).toHaveAttribute("data-theme", next)
  await page.getByRole("button", {
    name: next === "day" ? "日间，切换至夜间皮肤" : "夜间，切换至日间皮肤",
  }).click()
  await expect(html).toHaveAttribute("data-theme", current ?? "day")
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("crosspilot.workbench.tour.v1", "1")
  })
})

test("loads all three scenarios with the expected boundary labels", async ({ page }) => {
  const scenarios = [
    { id: "real", label: "真实快照", state: "证据不足" },
    { id: "limited", label: "演示·有限支持", state: "证据不足" },
    { id: "conflict", label: "演示·样本分歧", state: "证据不足" },
  ]

  for (const scenario of scenarios) {
    await page.goto(`/workbench?scenario=${scenario.id}`)
    await ensureHydrated(page)
    await expect(page.getByRole("heading", { name: "卖点验证工作台" })).toBeVisible()
    await expect(page.locator(".scenario-btn.active")).toContainText(scenario.label)
    await expect(page.locator("body")).toContainText(scenario.state)
  }
})

test("opens the workbench tour as a named dialog", async ({ page }) => {
  await page.goto("/workbench?scenario=real")
  await ensureHydrated(page)
  await page.getByRole("button", { name: "播放使用引导" }).click()

  const dialog = page.getByRole("dialog", { name: "工作台使用引导" })
  await expect(dialog).toBeVisible()
  await dialog.getByRole("button", { name: "稍后再说" }).click()
  await expect(dialog).toHaveCount(0)
})

test("falls back safely when local workspace storage is corrupted", async ({ page }) => {
  await page.goto("/workbench?scenario=real")
  await page.evaluate(() => {
    localStorage.setItem("crosspilot.workbench.real.旅行收纳包", "{broken-json")
  })
  await page.reload()
  await ensureHydrated(page)

  await expect(page.getByRole("alert")).toContainText("本机工作区读取失败")
  await expect(page.getByRole("heading", { name: "卖点验证工作台" })).toBeVisible()
})

test("closes an in-progress round draft when the scenario changes", async ({ page }) => {
  await page.goto("/workbench?scenario=real")
  await ensureHydrated(page)
  await page.getByText(/记录本轮验证结果/).click()
  await page.getByRole("button", { name: "开始记录本轮" }).click()
  await page.getByLabel("本轮观察").fill("这是一条尚未保存的观察。")

  await page.getByRole("button", { name: "演示·有限支持" }).click()

  await expect(page.getByText("场景或假设已切换，本轮草稿已关闭")).toBeVisible()
  await expect(page.getByLabel("本轮观察")).toHaveCount(0)
})

test("exports a demo case package with market-effect claims disabled", async ({ page }) => {
  await page.goto("/workbench?scenario=limited")
  await ensureHydrated(page)
  await page.getByText(/记录本轮验证结果/).click()
  const downloadPromise = page.waitForEvent("download")
  await page.getByRole("button", { name: "导出案例证据包" }).click()
  const download = await downloadPromise
  const path = await download.path()
  expect(path).not.toBeNull()

  const payload = JSON.parse(await readFile(path!, "utf8")) as {
    is_demo_data: boolean
    market_effect_claim_allowed: boolean
    scenario: string
    disclaimer: string
  }

  expect(download.suggestedFilename()).toBe("crosspilot-case-limited.json")
  expect(payload.is_demo_data).toBe(true)
  expect(payload.market_effect_claim_allowed).toBe(false)
  expect(payload.scenario).toBe("demo_limited")
  expect(payload.disclaimer).toContain("模拟演示数据")
})

test("encodes API search queries without losing special characters", async ({ page, request }) => {
  await page.goto("/workbench?scenario=real")
  await ensureHydrated(page)
  await page.getByPlaceholder("输入检索产品").fill("旅行&收纳 包")
  await page.getByRole("button", { name: "检索证据" }).click()

  await expect.poll(async () => {
    const response = await request.get("http://127.0.0.1:8000/__requests")
    const payload = await response.json() as { requests: Array<{ query?: string }> }
    return payload.requests.at(-1)?.query
  }, { timeout: 15_000 }).toBe("旅行&收纳 包")
})

test("keeps secondary workbench text above WCAG AA contrast in night mode", async ({ page }) => {
  await page.goto("/workbench?scenario=conflict&theme=night")
  await page.waitForFunction(() => {
    const app = document.querySelector("#__nuxt") as (Element & { __vue_app__?: unknown }) | null
    return Boolean(app?.__vue_app__)
  })

  const results = await page.evaluate(() => {
    const parseRgb = (value: string) => value.match(/[\d.]+/g)!.slice(0, 3).map(Number)
    const luminance = (rgb: number[]) => {
      const channels = rgb.map((value) => {
        const channel = value / 255
        return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4
      })
      return 0.2126 * channels[0]! + 0.7152 * channels[1]! + 0.0722 * channels[2]!
    }
    const backgroundOf = (element: Element) => {
      let current: Element | null = element
      while (current) {
        const color = getComputedStyle(current).backgroundColor
        if (color !== "transparent" && !/rgba\([^)]*,\s*0\)$/.test(color)) return parseRgb(color)
        current = current.parentElement
      }
      return [15, 15, 15]
    }

    return [
      ".wb__hypothesis-edit label > span",
      ".wb__hypothesis-counts",
      ".wb__draft-badge",
    ].map((selector) => {
      const element = document.querySelector(selector)
      if (!element) throw new Error(`Missing contrast target: ${selector}`)
      const foreground = luminance(parseRgb(getComputedStyle(element).color))
      const background = luminance(backgroundOf(element))
      return {
        selector,
        ratio: (Math.max(foreground, background) + 0.05) / (Math.min(foreground, background) + 0.05),
      }
    })
  })

  for (const result of results) {
    expect(result.ratio, result.selector).toBeGreaterThanOrEqual(4.5)
  }
})

test("renders the mobile workbench without horizontal overflow or hydration errors", async ({ page }) => {
  const pageErrors: string[] = []
  page.on("pageerror", (error) => pageErrors.push(error.message))
  await page.setViewportSize({ width: 390, height: 844 })

  await page.goto("/workbench?scenario=real")
  await ensureHydrated(page)
  await expect(page.getByRole("heading", { name: "卖点验证工作台" })).toBeVisible()

  const hasHorizontalOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth + 1,
  )
  expect(hasHorizontalOverflow).toBe(false)
  expect(pageErrors).toEqual([])
})
