<script setup lang="ts">
withDefaults(defineProps<{
  eyebrow?: string
  title: string
  description?: string
}>(), {})
</script>

<template>
  <header class="cp-page-header">
    <div class="cp-page-header__copy">
      <p v-if="eyebrow" class="cp-page-header__eyebrow">{{ eyebrow }}</p>
      <h1 class="cp-page-header__title">{{ title }}</h1>
      <p v-if="description" class="cp-page-header__description">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="cp-page-header__actions"><slot name="actions" /></div>
  </header>
</template>
