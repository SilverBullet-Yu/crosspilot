<script setup lang="ts">
withDefaults(defineProps<{
  tone?: "neutral" | "l1" | "l2" | "l3" | "demo" | "ok" | "warn" | "bad" | "info" | "manual" | "rule" | "review" | "irrelevant"
}>(), {
  tone: "neutral",
})

const toneClass: Record<string, string> = {
  l1: "badge--L1",
  l2: "badge--L2",
  l3: "badge--L3",
  demo: "badge--demo",
  ok: "badge--ok",
  warn: "badge--sizewarn",
  bad: "badge--bad",
  info: "badge--info",
  manual: "badge--method-manual",
  rule: "badge--method-rule",
  review: "badge--review",
  irrelevant: "badge--irrelevant",
}
</script>

<template>
  <span class="badge" :class="toneClass[tone]"><slot /></span>
</template>
