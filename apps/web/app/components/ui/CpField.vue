<script setup lang="ts">
withDefaults(defineProps<{
  label: string
  hint?: string
  error?: string
  required?: boolean
  wide?: boolean
}>(), {
  required: false,
  wide: false,
})
</script>

<template>
  <label class="cp-field" :class="{ 'cp-field--wide': wide }">
    <span class="cp-field__label">{{ label }}<span v-if="required" class="cp-field__required" aria-hidden="true">*</span></span>
    <slot />
    <span v-if="hint && !error" class="cp-field__hint">{{ hint }}</span>
    <span v-if="error" class="cp-field__error" role="alert">{{ error }}</span>
  </label>
</template>
