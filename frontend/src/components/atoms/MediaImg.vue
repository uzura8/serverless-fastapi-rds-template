<script lang="ts">
import type { PropType } from 'vue'
import { defineComponent, computed } from 'vue'
import { getAssetPath } from '@/utils/site'
// import LoadingSpinner from '@/components/molecules/LoadingSpinner.vue'

export default defineComponent({
  components: {
    // LoadingSpinner,
  },

  props: {
    imageUrl: {
      type: String as PropType<string>,
      default: '',
    },
    src: {
      type: String as PropType<string>,
      default: '',
    },
    imgSizeClass: {
      type: String as PropType<string>,
    },
    imgClass: {
      type: String as PropType<string>,
      default: '',
    },
    caption: {
      type: String as PropType<string>,
      default: '',
    },
    isDisplayCaption: {
      type: Boolean as PropType<boolean>,
      default: false,
    },
    // isLoading: {
    //   type: Boolean as PropType<boolean>,
    //   default: false,
    // },
  },

  setup(props) {
    const noImageUrl = (event: any): void => {
      // TODO: 型定義を追加する
      if (event.target instanceof HTMLImageElement === false) return
      if (event.target == null) return
      event.target.src = getAssetPath('img/noimage.jpg')
    }

    const imgTagClass = computed(() => {
      const classes: string[] = []
      if (props.imgSizeClass) classes.push(props.imgSizeClass)
      if (props.imgClass) classes.push(props.imgClass)
      return classes.join(' ')
    })

    //const activate = () => {
    //  if (props.isClickable === false) return
    //  contexst.emit('activate', imageUrl.value)
    //}

    return {
      noImageUrl,
      imgTagClass,
      //activate,
    }
  },
})
</script>

<template>
  <figure class="relative">
    <img
      :src="imageUrl"
      @error="noImageUrl"
      :class="imgTagClass"
      class="h-auto max-w-full"
      :alt="caption ? caption : ''"
    />
    <figcaption
      v-if="caption && isDisplayCaption"
      class="mt-2 text-sm text-center text-gray-500 dark:text-gray-400"
    >
      {{ caption }}
    </figcaption>
  </figure>
</template>
