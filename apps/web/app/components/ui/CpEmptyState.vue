<script setup lang="ts">
withDefaults(defineProps<{
  tone?: "neutral" | "warning" | "danger"
  title: string
  description?: string
}>(), {
  tone: "neutral",
})
</script>

<template>
  <div class="cp-empty" :class="`cp-empty--${tone}`">
    <p class="cp-empty__title">{{ title }}</p>
    <p v-if="description" class="cp-empty__description">{{ description }}</p>
    <div v-if="$slots.default || $slots.actions" class="cp-empty__content">
      <slot />
    </div>
    <div v-if="$slots.actions" class="cp-empty__actions"><slot name="actions" /></div>
  </div>
</template>
