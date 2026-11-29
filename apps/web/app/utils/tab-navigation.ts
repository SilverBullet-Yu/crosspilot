export interface NavigableTab {
  disabled?: boolean
}

export function nextTabIndex(
  items: readonly NavigableTab[],
  current: number,
  key: string,
): number | null {
  if (items.length === 0) return null
  let candidate: number
  if (key === "Home") candidate = 0
  else if (key === "End") candidate = items.length - 1
  else if (key === "ArrowRight") candidate = (current + 1) % items.length
  else if (key === "ArrowLeft") candidate = (current - 1 + items.length) % items.length
  else return null

  for (let step = 0; step < items.length; step += 1) {
    const index = (candidate + step) % items.length
    if (key !== "Home" && key !== "End" && index === current) continue
    if (!items[index]?.disabled) return index
  }
  return null
}
