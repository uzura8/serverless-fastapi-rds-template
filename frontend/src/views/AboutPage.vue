<script lang="ts">
import { defineComponent, onBeforeMount } from 'vue'
import { useI18n } from 'vue-i18n'
import { useHeadMeta } from '@/composables/useHeadMeta'
import BaseHeading from '@/components/atoms/BaseHeading.vue'

export default defineComponent({
  components: {
    BaseHeading,
  },

  setup() {
    const { t } = useI18n()
    const { setMeta } = useHeadMeta()

    const title = t('page.about')

    onBeforeMount(async () => {
      setMeta({ title })
    })

    return { title }
  },
})
</script>

<template>
  <div>
    <BaseHeading>
      {{ title }}
    </BaseHeading>
  </div>
</template>
