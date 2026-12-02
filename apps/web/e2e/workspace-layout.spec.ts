import { expect, test } from "@playwright/test"

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("crosspilot.workbench.tour.v1", "1"))
})

test("opens the public-style demo in the existing workbench without lifting the evidence gate", async ({ page }) => {
  await page.goto("/workspace?demo=1&theme=day")
  await page.waitForFunction(() => {
    const app = document.querySelector("#__nuxt") as (Element & { __vue_app__?: unknown }) | null
    return Boolean(app?.__vue_app__)
  })

  const evidence = page.getByRole("region", { name: "证据对照" })
  await expect(evidence.getByRole("heading", { name: "功能越多越好" })).toBeVisible()
  const current = evidence.locator(".wb__hypothesis-pane:visible")
  await expect(current.getByText("模拟样本存在分歧", { exact: true })).toBeVisible()
  await expect(current.getByText("证据不足", { exact: true })).toBeVisible()

  await page.getByRole("button", { name: /容量越大越好/ }).click()
  await expect(evidence.getByRole("heading", { name: "容量越大越好" })).toBeVisible()
  await expect(page.getByRole("region", { name: "下一步验证建议" })).toContainText("容量越大越好")
  await page.getByRole("button", { name: "恢复演示资料" }).click()
  await expect(evidence.getByRole("heading", { name: "功能越多越好" })).toBeVisible()
})

test("lays out the workbench under a horizontal navigation at 1280px", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 720 })
  await page.goto("/workbench?scenario=conflict&theme=day")

  await expect(page.locator(".wb__mobile-tabs")).toBeHidden()
  const navigation = page.getByRole("navigation", { name: "主导航" })
  await expect(navigation.getByRole("link", { name: "卖点验证工作台" })).toHaveAttribute("aria-current", "page")
  await expect(navigation.getByRole("link", { name: "知乎观点入口" })).toBeVisible()
  await expect(navigation.getByRole("link", { name: "中文经验与监管资料" })).toBeVisible()
  const [nav, left, center, right] = await Promise.all([
    navigation.boundingBox(),
    page.getByRole("region", { name: "产品与假设" }).boundingBox(),
    page.getByRole("region", { name: "证据对照" }).boundingBox(),
    page.getByRole("region", { name: "下一步验证建议" }).boundingBox(),
  ])
  expect(nav?.height).toBeCloseTo(67, 0)
  expect(left?.x).toBeCloseTo(37, 0)
  expect(left?.y).toBeCloseTo(center?.y ?? -1, 0)
  expect(right?.y).toBeCloseTo(center?.y ?? -1, 0)
  const total = left!.width + center!.width + right!.width
  expect(left!.width / total).toBeCloseTo(0.205, 2)
  expect(center!.width / total).toBeCloseTo(0.535, 2)
  expect(right!.width / total).toBeCloseTo(0.26, 2)
})

test("keeps research entry points navigable without claiming live collection", async ({ page }) => {
  await page.goto("/workspace?demo=1")
  await page.getByRole("link", { name: "知乎观点入口" }).click()
  await expect(page).toHaveURL(/\/zhihu$/)
  await expect(page.getByRole("heading", { name: /这个知乎观点.*放到海外市场还成立吗/ })).toBeVisible()
  await expect(page.getByText(/不进行实时检索/)).toBeVisible()
  await page.getByRole("link", { name: "中文经验与监管资料" }).click()
  await expect(page).toHaveURL(/\/research$/)
  await expect(page.getByRole("heading", { name: "中文经验与德国监管资料" })).toBeVisible()
  await expect(page.getByRole("main")).toContainText("不参与消费者偏好判定")
  await page.getByRole("link", { name: "历史验证项目" }).click()
  await expect(page).toHaveURL(/\/projects$/)
  await expect(page.getByRole("heading", { name: "历史验证项目" })).toBeVisible()
})
