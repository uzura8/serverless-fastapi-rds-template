<script lang="ts">
import { defineComponent } from 'vue'

export default defineComponent({
  props: {
    isUsedInLabel: {
      type: Boolean,
      default: true,
    },
  },
})
</script>

<template>
  <span
    class="text-danger-700"
    :class="{ 'ml-2': isUsedInLabel }"
  >
    *
  </span>
</template>
