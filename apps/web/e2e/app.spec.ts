import { expect, test } from "@playwright/test"

test("exposes document metadata, static discovery files, and matching accessible names", async ({ page, request }) => {
  await page.goto("/?theme=day")

  await expect(page.locator("html")).toHaveAttribute("lang", "zh-CN")
  await expect(page.locator('meta[name="description"]')).toHaveAttribute("content", /CrossPilot/)
  const logo = page.locator(".side__logo")
  const logoText = (await logo.innerText()).replace(/\s+/g, " ").trim()
  await expect(logo).toHaveAccessibleName(logoText)

  const themeButton = page.locator(".topbar__theme")
  await expect(themeButton).toHaveText("日间")
  await expect(themeButton).toHaveAttribute("aria-label", "日间，切换至夜间皮肤")

  const robots = await request.get("/robots.txt")
  expect(robots.ok()).toBe(true)
  expect(await robots.text()).toContain("Allow: /")

  const llms = await request.get("/llms.txt")
  expect(llms.ok()).toBe(true)
  expect(await llms.text()).toContain("Evidence Boundaries")
})
