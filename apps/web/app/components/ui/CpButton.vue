<script setup lang="ts">
const props = withDefaults(defineProps<{
  variant?: "primary" | "ghost"
  size?: "sm" | "md"
  to?: string
  type?: "button" | "submit" | "reset"
  disabled?: boolean
  loading?: boolean
  block?: boolean
}>(), {
  variant: "primary",
  size: "md",
  type: "button",
  disabled: false,
  loading: false,
  block: false,
})

const classes = computed(() => [
  "btn",
  `btn--${props.variant}`,
  props.size === "sm" ? "btn--sm" : undefined,
  props.block ? "cp-btn--block" : undefined,
  props.loading ? "btn--loading" : undefined,
])

function guardDisabled(event: MouseEvent) {
  if (props.disabled || props.loading) {
    event.preventDefault()
    event.stopImmediatePropagation()
  }
}
</script>

<template>
  <NuxtLink v-if="to" :to="to" :class="classes" :aria-disabled="disabled || loading || undefined" :aria-busy="loading || undefined" @click="guardDisabled">
    <span v-if="loading" class="cp-btn__spinner" aria-hidden="true"></span>
    <slot />
  </NuxtLink>
  <button v-else :type="type" :class="classes" :disabled="disabled || loading" :aria-busy="loading || undefined" @click="guardDisabled">
    <span v-if="loading" class="cp-btn__spinner" aria-hidden="true"></span>
    <slot />
  </button>
</template>
