<script lang="ts">
import { defineComponent, onBeforeMount } from 'vue'
import { useI18n } from 'vue-i18n'
import { useHeadMeta } from '@/composables/useHeadMeta'
import BaseHeading from '@/components/atoms/BaseHeading.vue'
import CatalogItemList from '@/components/organisms/CatalogItemList.vue'

export default defineComponent({
  components: {
    BaseHeading,
    CatalogItemList,
  },

  setup() {
    const { t } = useI18n()
    const { setMeta } = useHeadMeta()

    const title = t('page.catalogItems')

    onBeforeMount(() => {
      setMeta({ title })
    })

    return { title }
  },
})
</script>

<template>
  <!-- scroll behavior の動作の為に予め高さを確保 -->
  <div class="min-h-[calc(100dvh+800px)]">
    <BaseHeading title-size-class="text-xl md:text-2xl">
      {{ title }}
    </BaseHeading>

    <CatalogItemList class="mt-8" />
  </div>
</template>
