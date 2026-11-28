<script setup lang="ts">
withDefaults(defineProps<{
  as?: "section" | "div" | "article" | "aside"
  tone?: "default" | "soft" | "dashed" | "warning" | "danger"
  padding?: "none" | "sm" | "md" | "lg"
}>(), {
  as: "section",
  tone: "default",
  padding: "md",
})
</script>

<template>
  <component :is="as" class="cp-panel" :class="[`cp-panel--${tone}`, `cp-panel--padding-${padding}`]">
    <slot />
  </component>
</template>
