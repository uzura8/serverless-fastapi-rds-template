<script lang="ts">
import { defineComponent, useSlots, computed, type PropType } from 'vue'

export default defineComponent({
  props: {
    // 見出しタグ。h1/h2/h3のみサイズマップ、未指定はh1扱い
    as: { type: String as PropType<'h1' | 'h2' | 'h3'>, default: 'h1' },
    // <header> への追加クラス
    headerClass: { type: String, default: '' },
    // タイトルの「サイズだけ」を上書きしたい場合に指定（例: "text-4xl md:text-5xl"）
    titleSizeClass: { type: String, default: '' },

    // リード文 <p> のクラス
    pClass: {
      type: String,
      default: 'text-lg font-normal text-gray-500 lg:text-xl dark:text-gray-400',
    },
  },

  setup(props) {
    const slots = useSlots()
    const hasLead = computed(() => !!slots.lead)

    const baseHeadingCls =
      'mb-4 font-extrabold leading-none tracking-tight text-gray-700 dark:text-gray-200'

    const sizeMap: Record<'h1' | 'h2' | 'h3', string> = {
      h1: 'text-3xl md:text-4xl',
      h2: 'text-2xl md:text-3xl',
      h3: 'text-xl md:text-2xl',
    }

    // props.titleSizeClass があればそれを優先
    const sizeCls = computed(() => {
      const custom = (props.titleSizeClass || '').trim()
      return custom ? custom : (sizeMap[props.as] ?? sizeMap.h1)
    })

    const hClass = computed(() => `${baseHeadingCls} ${sizeCls.value}`)

    return { hasLead, hClass }
  },
})
</script>

<template>
  <header :class="headerClass">
    <component
      :is="as"
      :class="hClass"
    >
      <slot></slot>
    </component>

    <p
      v-if="hasLead"
      :class="pClass"
    >
      <slot name="lead"></slot>
    </p>
  </header>
</template>
