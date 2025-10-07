<script lang="ts">
import { defineComponent, computed } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useGlobalLoaderStore } from '@/stores/globalLoader.js'
import GlobalLoading from '@/components/molecules/GlobalLoading.vue'
import MainHeader from '@/components/organisms/MainHeader.vue'
import MainSideMenu from '@/components/organisms/MainSideMenu.vue'
import MainFooter from '@/components/organisms/MainFooter.vue'

export default defineComponent({
  components: {
    GlobalLoading,
    MainHeader,
    MainSideMenu,
    MainFooter,
  },

  setup() {
    const loader = useGlobalLoaderStore()
    const { isLoading: isGlobalLoading } = storeToRefs(loader)

    // route meta から columns を読む（未指定は 2）
    const route = useRoute()
    const columns = computed(() => (Number(route.meta.columns) === 1 ? 1 : 2))
    const hasAside = computed(() => columns.value === 2)

    // グリッドの有無（2カラム時のみグリッド）
    const layoutGridClass = computed(() =>
      hasAside.value ? 'lg:grid lg:grid-cols-12 h-full mx-auto' : 'h-full mx-auto',
    )

    // main カラムのクラス（1カラム時は全幅）
    const mainColClass = computed(() =>
      [
        hasAside.value ? 'lg:col-span-9 xl:col-span-10' : '',
        'w-full py-8 px-6 md:max-w-6xl md:mx-auto',
      ].join(' '),
    )

    return { isGlobalLoading, layoutGridClass, mainColClass, hasAside }
  },
})
</script>
<template>
  <div id="main-container">
    <GlobalLoading v-if="isGlobalLoading" />

    <div class="flex flex-col h-screen">
      <MainHeader />

      <div class="flex-1">
        <div :class="layoutGridClass">
          <main
            :class="mainColClass"
            id="main-content"
          >
            <RouterView />
          </main>

          <aside
            v-if="hasAside"
            class="lg:col-span-3 xl:col-span-2 px-6 py-8"
          >
            <MainSideMenu />
          </aside>
        </div>
      </div>

      <MainFooter />
    </div>
  </div>
</template>
