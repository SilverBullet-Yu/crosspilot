<script setup lang="ts">
import { useId } from "vue"

const props = withDefaults(defineProps<{
  label: string
  hint?: string
  error?: string
  required?: boolean
  wide?: boolean
}>(), {
  required: false,
  wide: false,
})

const id = useId()
const hintId = `${id}-hint`
const errorId = `${id}-error`
const describedBy = [props.hint ? hintId : "", props.error ? errorId : ""].filter(Boolean).join(" ") || undefined
</script>

<template>
  <label class="cp-field" :class="{ 'cp-field--wide': wide }" :for="id">
    <span class="cp-field__label">{{ label }}<span v-if="required" class="cp-field__required" aria-hidden="true">*</span></span>
    <slot
      :input-id="id"
      :described-by="describedBy"
      :invalid="error ? true : undefined"
      :required="required || undefined"
    />
    <span v-if="hint && !error" :id="hintId" class="cp-field__hint">{{ hint }}</span>
    <span v-if="error" :id="errorId" class="cp-field__error" role="alert">{{ error }}</span>
  </label>
</template>
