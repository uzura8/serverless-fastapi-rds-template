<script lang="ts">
import { defineComponent, onBeforeMount } from 'vue'
import { useHeadMeta } from '@/composables/useHeadMeta'
import BaseHeading from '@/components/atoms/BaseHeading.vue'

export default defineComponent({
  components: {
    BaseHeading,
  },

  setup() {
    const { setMeta } = useHeadMeta()
    onBeforeMount(async () => {
      setMeta()
    })
  },
})
</script>

<template>
  <div>
    <!-- <BaseHeading>{{ $t('page.top') }}</BaseHeading> -->

    <div class="mt-12 mx-auto w-full">
      <div class="space-y-6">
        <div
          class="rounded-base border border-gray-200 bg-white shadow-xs dark:border-gray-700 dark:bg-gray-800"
        >
          <div class="space-y-4 md:flex md:items-center md:justify-between md:gap-6 md:space-y-0">
            <RouterLink
              to="/catalog-items"
              class="block w-full h-full p-4 md:p-6 text-lg font-medium text-primary-600 dark:text-primary-500 hover:underline"
            >
              {{ $t('page.catalogItems') }}
            </RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
