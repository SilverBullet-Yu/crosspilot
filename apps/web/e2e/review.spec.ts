import { readFile } from "node:fs/promises"
import { expect, test } from "@playwright/test"

const snapshotSha256 = "a".repeat(64)

test("persists review drafts by snapshot and exports the reviewed import document", async ({ page }) => {
  await page.goto("/review")
  await expect(page.getByRole("heading", { name: "把规则判断变成可追溯的人工决定" })).toBeVisible()
  await expect(page.getByRole("button", { name: "保存本机草稿" })).toBeEnabled()
  await expect(page.getByText("review-e2e-1")).toBeVisible()

  await page.getByLabel("我已人工复核这条评论").check()
  await page.getByLabel("复核说明（必填）").fill("人工确认：评论明确描述手提行李容量。")
  await page.getByRole("button", { name: "保存本机草稿" }).click()
  await expect(page.getByRole("status")).toContainText("复核草稿已按快照版本保存")

  await page.reload()
  await expect(page.getByLabel("我已人工复核这条评论")).toBeChecked()
  await expect(page.getByLabel("复核说明（必填）")).toHaveValue(
    "人工确认：评论明确描述手提行李容量。",
  )

  const downloadPromise = page.waitForEvent("download")
  await page.getByRole("button", { name: "导出复核 JSON" }).click()
  const download = await downloadPromise
  const path = await download.path()
  expect(path).not.toBeNull()

  const payload = JSON.parse(await readFile(path!, "utf8")) as {
    source_snapshot_sha256: string
    authorization_scope: string[]
    is_demo_data: boolean
    cards: Array<{
      review_id: string
      classification_method: string
      classification_note: string
      review_required: boolean
    }>
  }

  expect(download.suggestedFilename()).toBe("crosspilot-l1-reviewed.json")
  expect(payload.source_snapshot_sha256).toBe(snapshotSha256)
  expect(payload.authorization_scope).toEqual(["internal_product_validation"])
  expect(payload.is_demo_data).toBe(false)
  expect(payload.cards[0]).toMatchObject({
    review_id: "review-e2e-1",
    classification_method: "manual",
    classification_note: "人工确认：评论明确描述手提行李容量。",
    review_required: false,
  })
})
