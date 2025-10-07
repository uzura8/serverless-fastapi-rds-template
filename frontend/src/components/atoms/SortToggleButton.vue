<script lang="ts">
import type { Order } from '@/types/Common'
import { computed, defineComponent } from 'vue'

export default defineComponent({
  props: {
    value: {
      type: String,
      required: false,
    },
    sort: {
      type: String,
      required: true,
    },
    order: {
      type: String as () => Order | '',
      required: true,
      allowedValues: ['asc', 'desc'],
    },
  },

  emits: ['changed'],

  setup(props, context) {
    const isActive = computed(() => props.sort === props.value)

    const onClick = () => {
      if (!props.value) return

      const nextOrder: Order = isActive.value ? (props.order === 'asc' ? 'desc' : 'asc') : 'asc'
      context.emit('changed', { sort: props.value, order: nextOrder })
    }

    return {
      isActive,
      onClick,
    }
  },
})
</script>

<template>
  <button
    @click="onClick"
    class="underline flex items-center justify-center mx-auto"
    :aria-pressed="isActive"
  >
    <slot></slot>

    <span
      v-if="isActive"
      class="ml-0.5 inline-flex"
    >
      <FontAwesomeIcon
        v-if="order === 'asc'"
        icon="sort-down"
        class="h-4 w-4"
      />
      <FontAwesomeIcon
        v-else
        icon="sort-up"
        class="h-4 w-4"
      />
    </span>
  </button>
</template>
