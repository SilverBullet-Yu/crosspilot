<script setup lang="ts">
withDefaults(defineProps<{
  tone?: "ok" | "bad" | "warn" | "info"
  numeric?: boolean
}>(), {
  tone: "info",
  numeric: false,
})
</script>

<template>
  <span class="status-pill" :class="[`status--${tone}`, { num: numeric }]"><slot /></span>
</template>
