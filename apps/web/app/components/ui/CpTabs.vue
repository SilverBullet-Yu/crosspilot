<script setup lang="ts">
import { nextTick, ref, useId } from "vue"

interface CpTabItem {
  value: string
  label: string
  disabled?: boolean
  panelId?: string
}

const props = withDefaults(defineProps<{
  items: CpTabItem[]
  modelValue: string
  label: string
  idPrefix?: string
}>(), {})
const emit = defineEmits<{ "update:modelValue": [value: string] }>()
const buttons = ref<HTMLButtonElement[]>([])
const generatedId = useId()
const tabId = (value: string) => `${props.idPrefix || generatedId}-tab-${value}`

function select(index: number, focus = false) {
  const item = props.items[index]
  if (!item || item.disabled) return
  emit("update:modelValue", item.value)
  if (focus) void nextTick(() => buttons.value[index]?.focus())
}

function onKeydown(event: KeyboardEvent, index: number) {
  let next = index
  if (event.key === "ArrowRight") next = (index + 1) % props.items.length
  else if (event.key === "ArrowLeft") next = (index - 1 + props.items.length) % props.items.length
  else if (event.key === "Home") next = 0
  else if (event.key === "End") next = props.items.length - 1
  else return
  event.preventDefault()
  for (let step = 0; step < props.items.length; step += 1) {
    const candidate = (next + step) % props.items.length
    if (!props.items[candidate]?.disabled) {
      select(candidate, true)
      break
    }
  }
}
</script>

<template>
  <div class="cp-tabs" role="tablist" :aria-label="label">
    <button
      v-for="(item, index) in items"
      :id="tabId(item.value)"
      :key="item.value"
      ref="buttons"
      type="button"
      role="tab"
      :aria-controls="item.panelId"
      :aria-selected="modelValue === item.value"
      :tabindex="modelValue === item.value ? 0 : -1"
      :disabled="item.disabled"
      @click="select(index)"
      @keydown="onKeydown($event, index)"
    >
      {{ item.label }}
    </button>
  </div>
</template>
