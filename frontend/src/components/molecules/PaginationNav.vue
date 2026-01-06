<script lang="ts">
import { defineComponent, computed, type PropType } from 'vue'
import {
  RouterLink,
  type LocationQuery,
  type LocationQueryRaw,
  type RouteLocationRaw,
} from 'vue-router'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'

export default defineComponent({
  name: 'PaginationUnified',
  components: { RouterLink, FontAwesomeIcon },

  props: {
    page: { type: Number, required: true }, // 現在ページ(>=1)
    count: { type: Number, required: true }, // 1ページ件数（perPage）
    total: { type: Number, required: true }, // 総件数
    pages: { type: Number, required: false }, // 総ページ数（任意）
    currentParams: {
      type: Object as PropType<LocationQuery | undefined>,
      default: undefined,
    },
    basePath: { type: String, default: '/' },
    navLength: { type: Number, default: 5 }, // PC表示ボタン数（最低3）
    hash: { type: String, default: '' },
    edgeNav: { type: Boolean, default: true }, // PC：最初/最後ボタンの一括ON/OFF
  },

  setup(props) {
    // 初期 pages=1 に引きずられないよう、計算値と props.pages の大きい方を採用
    const totalPages = computed(() => {
      const byCalc = Math.max(
        1,
        Math.ceil(Number(props.total ?? 0) / Math.max(1, Number(props.count ?? 1))),
      )
      const p = props.pages
      const byProps = p != null && Number.isFinite(p) && p > 0 ? Number(p) : 0
      return Math.max(byCalc, byProps)
    })

    const clamp = (n: number, min: number, max: number) => Math.max(min, Math.min(max, n))
    const cur = computed(() => clamp(props.page || 1, 1, totalPages.value))
    const showPager = computed(() => totalPages.value > 1)

    // PC 用の表示幅
    const safeNavLen = computed(() => Math.max(3, Math.floor(props.navLength))) // 最低3

    // ハッシュ正規化（空は付与しない）
    const linkHash = computed(() => {
      const h = (props.hash || '').trim()
      if (!h) return undefined
      return h.startsWith('#') ? h : `#${h}`
    })

    // PC: ページ番号配列（両端固定）
    const pageItems = computed<(number | 'ellipsis')[]>(() => {
      const tp = totalPages.value
      const c = cur.value
      const half = Math.floor(safeNavLen.value / 2)

      let start = c - half
      let end = c + half
      if (safeNavLen.value % 2 === 0) end -= 1

      if (start < 1) {
        end += 1 - start
        start = 1
      }
      if (end > tp) {
        start -= end - tp
        end = tp
      }
      start = Math.max(1, start)
      end = Math.min(tp, end)

      const nums: (number | 'ellipsis')[] = []
      if (start > 1) {
        nums.push(1)
        if (start > 2) nums.push('ellipsis')
      }
      for (let i = start; i <= end; i++) nums.push(i)
      if (end < tp) {
        if (end < tp - 1) nums.push('ellipsis')
        nums.push(tp)
      }
      return nums
    })

    const canPrev = computed(() => cur.value > 1)
    const canNext = computed(() => cur.value < totalPages.value)
    const prevPage = computed(() => clamp(cur.value - 1, 1, totalPages.value))
    const nextPage = computed(() => clamp(cur.value + 1, 1, totalPages.value))

    function buildQuery(next: number): LocationQueryRaw {
      const base: LocationQueryRaw = { ...(props.currentParams ?? {}) }
      if (next <= 1) delete (base as any).page
      else base.page = String(next)
      return base
    }

    function to(next: number): RouteLocationRaw {
      return { path: props.basePath, query: buildQuery(next), hash: linkHash.value }
    }

    // Tailwind classes（PC）
    const baseItem =
      'flex items-center justify-center px-4 h-10 leading-tight border focus:outline-hidden select-none'
    const normalItem = `${baseItem} text-gray-500 bg-white border-gray-300 hover:bg-gray-100 hover:text-gray-700 dark:bg-gray-800 dark:border-gray-700 dark:text-gray-400 dark:hover:bg-gray-700 dark:hover:text-white`
    const activeItem = `${baseItem} z-10 text-blue-600 border-blue-300 bg-blue-50 hover:bg-blue-100 hover:text-blue-700 dark:border-gray-700 dark:bg-gray-700 dark:text-white`
    const disabledItem = `${baseItem} text-gray-300 bg-gray-50 border-gray-200 cursor-not-allowed dark:bg-gray-800 dark:border-gray-700 dark:text-gray-600`
    const edgeL = 'rounded-s-base'
    const edgeR = 'rounded-e-base'

    // SP 用の簡易クラス
    const spBtn = 'px-3 py-2 border rounded-sm text-sm'
    const spBtnOn = `${spBtn} text-gray-700 bg-white hover:bg-gray-100`
    const spBtnOff = `${spBtn} text-gray-300 bg-gray-50 cursor-not-allowed`

    return {
      totalPages,
      cur,
      showPager,
      pageItems,
      canPrev,
      canNext,
      prevPage,
      nextPage,
      normalItem,
      activeItem,
      disabledItem,
      edgeL,
      edgeR,
      spBtnOn,
      spBtnOff,
      to,
    }
  },
})
</script>

<template>
  <div>
    <nav
      v-if="showPager"
      class="hidden md:block"
      aria-label="Pagination (desktop)"
    >
      <ul class="flex justify-center items-center -space-x-px h-10 text-base">
        <!-- First -->
        <li v-if="edgeNav">
          <RouterLink
            v-if="cur > 1"
            :to="to(1)"
            :class="[normalItem, edgeL]"
            aria-label="First page"
          >
            <span class="sr-only">First</span>
            <FontAwesomeIcon
              icon="angles-left"
              class="w-3 h-3 rtl:rotate-180"
            />
          </RouterLink>
          <span
            v-else
            :class="[disabledItem, edgeL]"
            aria-disabled="true"
          >
            <span class="sr-only">First</span>
            <FontAwesomeIcon
              icon="angles-left"
              class="w-3 h-3 rtl:rotate-180"
            />
          </span>
        </li>

        <!-- Prev -->
        <li>
          <RouterLink
            v-if="canPrev"
            :to="to(prevPage)"
            :class="[normalItem, !edgeNav && edgeL]"
            aria-label="Previous page"
          >
            <span class="sr-only">Previous</span>
            <FontAwesomeIcon
              icon="angle-left"
              class="w-3 h-3"
            />
          </RouterLink>
          <span
            v-else
            :class="[disabledItem, !edgeNav && edgeL]"
            aria-disabled="true"
          >
            <span class="sr-only">Previous</span>
            <FontAwesomeIcon
              icon="angle-left"
              class="w-3 h-3"
            />
          </span>
        </li>

        <!-- Numbers -->
        <li
          v-for="(p, i) in pageItems"
          :key="`p-${i}-${p}`"
        >
          <span
            v-if="p === 'ellipsis'"
            :class="normalItem"
            >&hellip;</span
          >
          <RouterLink
            v-else-if="p !== cur"
            :to="to(p as number)"
            :class="normalItem"
          >
            {{ p }}
          </RouterLink>
          <span
            v-else
            :class="activeItem"
            aria-current="page"
            >{{ p }}</span
          >
        </li>

        <!-- Next -->
        <li>
          <RouterLink
            v-if="canNext"
            :to="to(nextPage)"
            :class="[normalItem, !edgeNav && edgeR]"
            aria-label="Next page"
          >
            <span class="sr-only">Next</span>
            <FontAwesomeIcon
              icon="angle-right"
              class="w-3 h-3 rtl:rotate-180"
            />
          </RouterLink>
          <span
            v-else
            :class="[disabledItem, !edgeNav && edgeR]"
            aria-disabled="true"
          >
            <span class="sr-only">Next</span>
            <FontAwesomeIcon
              icon="angle-right"
              class="w-3 h-3 rtl:rotate-180"
            />
          </span>
        </li>

        <!-- Last -->
        <li v-if="edgeNav">
          <RouterLink
            v-if="cur < totalPages"
            :to="to(totalPages)"
            :class="[normalItem, edgeR]"
            aria-label="Last page"
          >
            <span class="sr-only">Last</span>
            <FontAwesomeIcon
              icon="angles-right"
              class="w-3 h-3 rtl:rotate-180"
            />
          </RouterLink>
          <span
            v-else
            :class="[disabledItem, edgeR]"
            aria-disabled="true"
          >
            <span class="sr-only">Last</span>
            <FontAwesomeIcon
              icon="angles-right"
              class="w-3 h-3 rtl:rotate-180"
            />
          </span>
        </li>
      </ul>
    </nav>

    <nav
      v-if="showPager"
      class="md:hidden"
      aria-label="Pagination (mobile)"
    >
      <div class="flex items-center justify-between">
        <!-- 左：前 -->
        <div class="flex items-center gap-2">
          <RouterLink
            v-if="canPrev"
            :to="to(prevPage)"
            :class="spBtnOn"
            class="space-x-1"
            aria-label="Previous page"
          >
            <FontAwesomeIcon
              icon="angle-left"
              class="w-4 h-4 text-gray-400"
            />
            <span>{{ $t('common.toPrev') }}</span>
          </RouterLink>
          <span
            v-else
            :class="spBtnOff"
            class="space-x-1"
            aria-disabled="true"
          >
            <FontAwesomeIcon
              icon="angle-left"
              class="w-4 h-4 text-gray-400"
            />
            <span>{{ $t('common.toPrev') }}</span>
          </span>
        </div>

        <div class="text-sm text-gray-700">
          <span
            aria-current="page"
            class="space-x-4"
          >
            <span>{{ $t('common.page') }}</span>
            <span class="space-x-2">
              <span class="font-semibold text-base text-gray-600 dark:text-gray-400">
                {{ cur }}
              </span>
              <span>/</span>
              <span class="font-semibold text-base text-gray-600 dark:text-gray-400">
                {{ totalPages }}
              </span>
            </span>
          </span>
        </div>

        <!-- 右：次 -->
        <div class="flex items-center gap-2">
          <RouterLink
            v-if="canNext"
            :to="to(nextPage)"
            :class="spBtnOn"
            class="space-x-1"
            aria-label="Next page"
          >
            <span>{{ $t('common.toNext') }}</span>
            <FontAwesomeIcon
              icon="angle-right"
              class="w-4 h-4 text-gray-400"
            />
          </RouterLink>
          <span
            v-else
            :class="spBtnOff"
            class="space-x-1"
            aria-disabled="true"
            aria-label="Next page"
          >
            <span>{{ $t('common.toNext') }}</span>
            <FontAwesomeIcon
              icon="angle-right"
              class="w-4 h-4 text-gray-400"
            />
          </span>
        </div>
      </div>
    </nav>
  </div>
</template>
