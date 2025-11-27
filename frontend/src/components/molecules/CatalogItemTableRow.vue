<script lang="ts">
import type { CatalogInfo } from '@/types/Service'
import { itemImageUrl } from '@/utils/site.js'
import type { components } from '@/types/api/types'
import { computed, defineComponent } from 'vue'
import config from '@/configs/config.json'
import catalogs from '@/configs/catalogs.json'
import MediaImg from '@/components/atoms/MediaImg.vue'

type CatalogPageItem = components['schemas']['CatalogPageItemSchema']

export default defineComponent({
  components: {
    MediaImg,
  },

  props: {
    catalogItem: {
      type: Object as () => CatalogPageItem,
      required: true,
    },
  },

  setup(props) {
    const catalogCode = computed((): string => {
      return props.catalogItem.catalogCode || ''
    })

    const catalog = computed((): CatalogInfo | null => {
      const item = catalogs.find((c) => c.value === catalogCode.value)
      return item ? item : null
    })
    // const catalogLabel = computed((): string => {
    //   return catalog.value ? catalog.value.label : ''
    // })

    const catalogPrefix = computed((): string => {
      return catalog.value ? catalog.value.meta.prefix : ''
    })

    const planningCode = computed((): string => {
      return props.catalogItem.planningCode || ''
    })

    const planningCodeLabel = computed((): string => {
      const s = String(planningCode.value).padStart(8, '0')
      const year = s.slice(0, 4) // "2025"
      const month = parseInt(s.slice(4, 6), 10) // 10 → 10月
      const count = parseInt(s.slice(6, 8), 10) / 10 // 50 → 5回
      return `${year}年${month}月${count}回`
    })

    const catalogPage = computed((): number => {
      return props.catalogItem.pageNumber
    })

    const planningCodeForFilename = computed((): string => {
      return planningCode.value.replace(/0+$/, '')
    })

    const catalogFileName = computed((): string => {
      return `${catalogPrefix.value}${planningCodeForFilename.value}p${catalogPage.value}.pdf`
    })

    const catalogUrl = computed((): string => {
      return `${config.media.url}/${config.service.catalog.path}/${planningCode.value}/${catalogCode.value}/${catalogFileName.value}`
    })

    const catalogItemImageUrl = computed((): string => {
      if (!props.catalogItem.imageCode) {
        return ''
      }
      return itemImageUrl(props.catalogItem.imageCode, 'S')
    })

    return {
      // catalogLabel,
      catalogUrl,
      planningCode,
      planningCodeLabel,
      catalogItemImageUrl,
    }
  },
})
</script>

<template>
  <tr class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 border-gray-200">
    <td class="py-1 text-center align-middle">
      <MediaImg
        :image-url="catalogItemImageUrl"
        img-class="size-[100px] object-contain"
        :alt="catalogItem.label"
      />
    </td>
    <th
      scope="row"
      class="px-6 py-4 font-medium text-gray-900 whitespace-nowrap dark:text-white"
    >
      {{ catalogItem.itemCode }}
    </th>
    <td class="px-6 py-4">{{ catalogItem.label }}</td>
    <td class="px-6 py-4">{{ planningCodeLabel }}</td>
    <td class="px-6 py-4 text-xs">
      <p>{{ catalogItem.catalogLabel }}</p>
    </td>
    <td class="px-6 py-4 text-xs">
      <p>{{ catalogItem.pageNumber }}</p>
    </td>
    <td class="px-6 py-4">
      <p>{{ catalogItem.slotSize }}</p>
      <p>({{ catalogItem.slotArea }})</p>
    </td>
    <td class="px-6 py-4">
      <a
        :href="catalogUrl"
        target="_blank"
      >
        <FontAwesomeIcon
          icon="file-pdf"
          class="w-5 h-5 font-medium text-primary-600 dark:text-primary-500 hover:underline"
        />
      </a>
    </td>
  </tr>
</template>
