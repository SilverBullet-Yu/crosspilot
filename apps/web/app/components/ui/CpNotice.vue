<script setup lang="ts">
withDefaults(defineProps<{
  tone?: "neutral" | "info" | "warning" | "danger" | "success" | "demo"
  title?: string
  role?: "status" | "alert" | "note"
}>(), {
  tone: "neutral",
  role: "status",
})
</script>

<template>
  <div class="cp-notice" :class="`cp-notice--${tone}`" :role="role">
    <strong v-if="title" class="cp-notice__title">{{ title }}</strong>
    <div class="cp-notice__body"><slot /></div>
  </div>
</template>
