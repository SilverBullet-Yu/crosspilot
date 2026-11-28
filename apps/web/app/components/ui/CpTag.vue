<script setup lang="ts">
withDefaults(defineProps<{
  tone?: "neutral" | "demo" | "ok" | "warn" | "bad" | "info"
}>(), {
  tone: "neutral",
})
</script>

<template>
  <span class="tag" :class="`tag--${tone}`"><slot /></span>
</template>
