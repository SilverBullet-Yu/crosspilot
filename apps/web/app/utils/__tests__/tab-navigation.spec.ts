import { describe, expect, it } from "vitest"
import { nextTabIndex } from "../tab-navigation"

describe("nextTabIndex", () => {
  const items = [{}, { disabled: true }, {}]

  it("moves forward and skips disabled tabs", () => {
    expect(nextTabIndex(items, 0, "ArrowRight")).toBe(2)
  })

  it("moves backward and skips disabled tabs", () => {
    expect(nextTabIndex(items, 2, "ArrowLeft")).toBe(0)
  })

  it("supports Home and End", () => {
    expect(nextTabIndex(items, 1, "Home")).toBe(0)
    expect(nextTabIndex(items, 0, "End")).toBe(2)
  })

  it("wraps around and returns null when all tabs are disabled", () => {
    expect(nextTabIndex(items, 2, "ArrowRight")).toBe(0)
    expect(nextTabIndex([{ disabled: true }], 0, "ArrowRight")).toBeNull()
    expect(nextTabIndex([], 0, "ArrowRight")).toBeNull()
  })
})
