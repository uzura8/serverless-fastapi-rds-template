<script lang="ts">
import type { SelectOption, Order } from '@/types/Common'
import type { components } from '@/types/api/types'
import type { GetCatalogItemsQuery } from '@/types/api/Common'
import { computed, defineComponent, onBeforeMount, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useGlobalLoaderStore } from '@/stores/globalLoader.js'
import { PlanningApi, CatalogApi, CatalogItemApi } from '@/apis'
import { isValidPlanningCode } from '@/utils/service'
import { buttonClass } from '@/utils/style'
import { queryToInt, queryToStr } from '@/utils/router'
import config from '@/configs/config.json'
import FormSelectField from '@/components/molecules/FormSelectField.vue'
import FormInputNumberField from '@/components/molecules/FormInputNumberField.vue'
import FormInputField from '@/components/molecules/FormInputField.vue'
import CatalogItemTableRow from '@/components/molecules/CatalogItemTableRow.vue'
import MediaImg from '@/components/atoms/MediaImg.vue'
import PaginationNav from '@/components/molecules/PaginationNav.vue'
import SortToggleButton from '@/components/atoms/SortToggleButton.vue'

type Planning = components['schemas']['PlanningSchema']
type Catalog = components['schemas']['CatalogSchema']
type CatalogPageItem = components['schemas']['CatalogPageItemSchema']
type GetCatalogItemsResponse =
  components['schemas']['Page_TypeVar_Customized_CatalogPageItemSchema_']

export interface FieldErrors {
  planningCode: string
  catalogCode: string
  slotAreas: string[]
  itemCode: string
}

export interface SortObject {
  sort: string
  order: Order | ''
}

export default defineComponent({
  components: {
    FormSelectField,
    FormInputNumberField,
    FormInputField,
    CatalogItemTableRow,
    MediaImg,
    PaginationNav,
    SortToggleButton,
  },

  setup() {
    const route = useRoute()
    const router = useRouter()
    const globalLoader = useGlobalLoaderStore()

    const basePath = computed(() => route.path)
    const listSelectorId = 'main-list'

    const errors = ref<FieldErrors>({
      planningCode: '',
      catalogCode: '',
      slotAreas: [],
      itemCode: '',
    })
    const hasErrors = computed(() =>
      Object.values(errors.value).some((error) => {
        if (Array.isArray(error)) {
          return error.length > 0
        }
        return error !== ''
      })
    )

    // const catalogItems = ref<ItemInfo[]>([])
    const planningCode = ref<string>((route.query.planningCode as string) || '')
    const plannings = ref<Planning[]>([])
    const isLoadingPlannings = ref<boolean>(false)
    const planningSelectOptions = computed<SelectOption[]>(() => {
      return plannings.value.map((p: Planning) => ({
        value: p.code,
        label: p.label,
      }))
    })
    const setPlannings = async () => {
      try {
        isLoadingPlannings.value = true
        plannings.value = await PlanningApi.getList() // Assuming this returns a list of Planning objects
      } catch (error) {
        console.error('Failed to load planning codes:', error)
        return null
      } finally {
        isLoadingPlannings.value = false
      }
    }
    const validatePlanningCode = () => {
      errors.value.planningCode = ''
      planningCode.value = planningCode.value.trim()
      if (planningCode.value) {
        if (!isValidPlanningCode(planningCode.value)) {
          errors.value.planningCode = '企画回の形式が正しくありません'
        } else if (plannings.value.length > 0) {
          const found = plannings.value.find((p) => p.code === planningCode.value)
          if (!found) {
            errors.value.planningCode = '企画回が正しくありません'
          }
        }
      }
    }

    const catalogCode = ref<string>((route.query.catalogCode as string) || '')
    const catalogs = ref<Catalog[]>([])
    const isLoadingCatalogs = ref<boolean>(false)
    const catalogSelectOptions = computed<SelectOption[]>(() => {
      return catalogs.value.map((c: Catalog) => ({
        value: c.code,
        label: c.label,
      }))
    })
    const setCatalogs = async () => {
      try {
        isLoadingCatalogs.value = true
        catalogs.value = await CatalogApi.getList() // Assuming this returns a list of Catalog objects
      } catch (error) {
        console.error('Failed to load catalog codes:', error)
        return null
      } finally {
        isLoadingCatalogs.value = false
      }
    }
    const validateCatalogCode = () => {
      errors.value.catalogCode = ''
      catalogCode.value = catalogCode.value.trim()
      if (catalogs.value.length > 0 && catalogCode.value) {
        if (!catalogs.value.some((c) => c.code === catalogCode.value)) {
          errors.value.catalogCode = 'カタログコードが正しくありません'
        }
      }
    }

    const slotAreaMin = ref<number | null>(null)
    const slotAreaMax = ref<number | null>(null)
    const validateSlotArea = () => {
      errors.value.slotAreas = []
      if (!slotAreaMin.value) slotAreaMin.value = null
      if (!slotAreaMax.value) slotAreaMax.value = null

      if (slotAreaMin.value !== null) {
        if (typeof slotAreaMin.value !== 'number' || Number.isNaN(slotAreaMin.value)) {
          errors.value.slotAreas.push('最小値には数値を入力してください')
        } else if (slotAreaMin.value < 0) {
          errors.value.slotAreas.push('最小値は0以上です')
        }
      }
      if (slotAreaMax.value !== null) {
        if (typeof slotAreaMax.value !== 'number' || Number.isNaN(slotAreaMax.value)) {
          errors.value.slotAreas.push('最大値には数値を入力してください')
        } else if (slotAreaMax.value < 0) {
          errors.value.slotAreas.push('使用コマ面積の最大値は0以上です')
        }
      }
      if (
        slotAreaMin.value !== null &&
        slotAreaMax.value !== null &&
        slotAreaMin.value > slotAreaMax.value
      ) {
        errors.value.slotAreas.push('使用コマ面積の最小値は最大値以下でなければなりません')
      }
    }

    const itemCode = ref<string>((route.query.itemCode as string) || '')
    const validateItemCode = () => {
      errors.value.itemCode = ''
      itemCode.value = itemCode.value.trim()
      if (itemCode.value) {
        if (!/^[0-9]{8}$/.test(itemCode.value)) {
          errors.value.itemCode = '商品コードが正しくありません'
        }
      }
    }

    const page = ref<number>(queryToInt(route.query.page, 1))
    const count = ref<number>(queryToInt(route.query.count, config.common.pagerCount))
    const validatePage = () => {
      if (typeof page.value !== 'number' || Number.isNaN(page.value) || page.value < 1) {
        page.value = 1
      } else {
        page.value = Math.floor(page.value)
      }
    }
    const validateCount = () => {
      if (typeof count.value !== 'number' || Number.isNaN(count.value) || count.value < 1) {
        count.value = config.common.pagerCount
      } else {
        count.value = Math.floor(count.value)
      }
    }
    const total = ref<number>(0)
    const totalPages = ref<number>(1)

    const sort = ref<string>(queryToStr(route.query.sort) || 'item_code')
    const allowedSorts = ['item_code', 'planning_code', 'slot_area']
    const validateSort = () => {
      if (sort.value && !allowedSorts.includes(sort.value)) sort.value = ''
    }

    const order = ref<Order | ''>((queryToStr(route.query.order) as Order) || 'asc')
    const allowedOrders = ['asc', 'desc']
    const validateOrder = () => {
      if (order.value && !allowedOrders.includes(order.value)) order.value = ''
    }

    const validateAll = () => {
      validatePlanningCode()
      validateCatalogCode()
      validateSlotArea()
      validateItemCode()
      validatePage()
      validateCount()
      validateSort()
      validateOrder()
    }

    const clearSlotAreas = () => {
      slotAreaMin.value = null
      slotAreaMax.value = null
    }

    const resetAll = () => {
      planningCode.value = ''
      catalogCode.value = ''
      slotAreaMin.value = null
      slotAreaMax.value = null
      itemCode.value = ''
      page.value = 1
      sort.value = 'item_code'
      order.value = 'asc'
      errors.value = {
        planningCode: '',
        catalogCode: '',
        slotAreas: [],
        itemCode: '',
      }
      router.push({ path: basePath.value }) // Reset route to base path
    }

    // --- URL → フォーム同期関数 ---
    const setCurrentParams = () => {
      const q = route.query
      planningCode.value = typeof q.planningCode === 'string' ? q.planningCode : ''
      catalogCode.value = typeof q.catalogCode === 'string' ? q.catalogCode : ''

      if (typeof q.slotAreaMin === 'string' && q.slotAreaMin !== '') {
        const n = Number(q.slotAreaMin)
        slotAreaMin.value = Number.isFinite(n) ? n : null
      } else {
        slotAreaMin.value = null
      }

      if (typeof q.slotAreaMax === 'string' && q.slotAreaMax !== '') {
        const n = Number(q.slotAreaMax)
        slotAreaMax.value = Number.isFinite(n) ? n : null
      } else {
        slotAreaMax.value = null
      }

      itemCode.value = typeof q.itemCode === 'string' ? q.itemCode : ''

      page.value = queryToInt(q.page, 1)
      count.value = queryToInt(q.count, config.common.pagerCount)

      sort.value = queryToStr(q.sort) || 'item_code'
      order.value = (queryToStr(q.order) as Order) || 'asc'
    }

    // --- フォーム → URL 用 computed ---
    const currentParams = computed<GetCatalogItemsQuery>(() => {
      const raw = {
        page: page.value,
        count: count.value,
        planningCode: planningCode.value,
        catalogCode: catalogCode.value,
        slotAreaMin: slotAreaMin.value,
        slotAreaMax: slotAreaMax.value,
        itemCode: itemCode.value,
        sort: sort.value,
        order: order.value,
      }
      // null や '' を除外
      return Object.fromEntries(
        Object.entries(raw).filter(([_, v]) => v != null && v !== '')
      ) as GetCatalogItemsQuery
    })

    const isEmptyParams = computed((): boolean => {
      // currentParams.value のキー数が 0 なら、すべて未指定（＝空）ということ
      return Object.keys(currentParams.value).length === 0
    })

    const catalogItems = ref<CatalogPageItem[]>([])

    const fetchCatalogItems = async () => {
      if (isEmptyParams.value) return // 未指定の場合は何もしない

      validateAll()
      if (hasErrors.value) return

      try {
        globalLoader.updateLoading(true)
        const res = await CatalogItemApi.getList(currentParams.value) // Assuming this returns a list of CatalogItem objects
        // catalogItems.value = []
        catalogItems.value = res.items as CatalogPageItem[]
        total.value = res.total || 0
        totalPages.value = res.pages || 1
        window.dispatchEvent(new Event('content:ready'))
      } catch (error) {
        console.error('Failed to load catalog items:', error)
        return null
      } finally {
        globalLoader.updateLoading(false)
      }
    }

    const executeSearch = () => {
      validateAll()
      if (hasErrors.value) return

      page.value = 1 // 検索実行時は1ページ目に戻す
      router.push({
        path: basePath.value,
        query: currentParams.value,
        hash: `#${listSelectorId}`,
      })
    }

    const changeSort = (newSort: SortObject) => {
      sort.value = newSort.sort
      order.value = newSort.order
      validateSort()
      validateOrder()
      if (hasErrors.value) return

      page.value = 1 // ソート変更時は1ページ目に戻す

      router.push({
        path: basePath.value,
        query: {
          ...currentParams.value,
          sort: sort.value,
          order: order.value,
        },
        // hash: `#${listSelectorId}`,
        state: { keepPosition: true }, // URL以外で Router に指示を与える
      })
    }

    watch(
      () => route.query,
      () => {
        setCurrentParams()
        fetchCatalogItems()
      }
    )

    onBeforeMount(async () => {
      setPlannings()
      setCatalogs()
      setCurrentParams()
      fetchCatalogItems()
    })

    return {
      listSelectorId,
      basePath,
      errors,
      catalogItems,
      planningCode,
      planningSelectOptions,
      validatePlanningCode,
      catalogs,
      catalogCode,
      catalogSelectOptions,
      validateCatalogCode,
      slotAreaMin,
      slotAreaMax,
      validateSlotArea,
      itemCode,
      validateItemCode,
      clearSlotAreas,
      executeSearch,
      hasErrors,
      resetAll,
      buttonClass,
      page,
      count,
      total,
      totalPages,
      currentParams,
      sort,
      order,
      changeSort,
    }
  },
})
</script>

<template>
  <div>
    <div
      class="p-6 bg-white border border-gray-200 rounded-base shadow-2xs dark:bg-gray-800 dark:border-gray-700"
    >
      <h5 class="mb-8 text-xl font-semibold tracking-tight text-gray-600 dark:text-white">
        検索条件
      </h5>
      <div class="space-y-8">
        <div>
          <label class="block mb-2 text-sm font-medium text-gray-900 dark:text-white">
            <span>企画回</span>
          </label>
          <div class="flex items-center space-x-2">
            <FormSelectField
              v-model="planningCode"
              labelText=""
              :is-width-full="false"
              :option-objs="planningSelectOptions"
              :error-text="errors.planningCode"
              @change="validatePlanningCode"
            />
            <button
              class="text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="planningCode = ''"
            >
              クリア
            </button>
          </div>
        </div>
        <div>
          <label class="block mb-2 text-sm font-medium text-gray-900 dark:text-white">
            <span>カタログ</span>
          </label>
          <div class="flex items-center space-x-2">
            <FormSelectField
              v-model="catalogCode"
              labelText=""
              :is-width-full="false"
              :option-objs="catalogSelectOptions"
              :error-text="errors.catalogCode"
              @change="validateCatalogCode"
            />
            <button
              class="text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="catalogCode = ''"
            >
              クリア
            </button>
          </div>
        </div>
        <div>
          <label
            class="block mb-2 text-sm font-medium text-gray-900 dark:text-white"
            :class="{ 'text-danger-700 dark:text-danger-500': errors.slotAreas.length }"
          >
            <span>使用コマ面積</span>
          </label>

          <div
            class="flex flex-col space-y-2 sm:flex-row sm:space-y-0 sm:space-x-4 sm:items-center"
          >
            <div class="flex items-center space-x-1">
              <FormInputNumberField
                v-model="slotAreaMin"
                :is-width-full="false"
                :is-enable-stepper-button="false"
                @blur="validateSlotArea"
              />
              <span>以上</span>
            </div>

            <div class="flex items-center space-x-1">
              <FormInputNumberField
                v-model="slotAreaMax"
                :is-width-full="false"
                :is-enable-stepper-button="false"
                @blur="validateSlotArea"
              />
              <span>以下</span>
            </div>

            <!-- sm以上用 クリアボタン -->
            <button
              class="hidden sm:inline text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="clearSlotAreas"
            >
              クリア
            </button>
          </div>

          <ul
            v-if="errors.slotAreas.length"
            class="mt-2 text-xs text-danger-700 dark:text-danger-500"
          >
            <li
              v-for="(error, index) in errors.slotAreas"
              :key="index"
            >
              {{ error }}
            </li>
          </ul>

          <!-- モバイル用 クリアボタン -->
          <button
            class="mt-2 sm:hidden text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
            @click="clearSlotAreas"
          >
            クリア
          </button>
        </div>

        <!-- <FormInputField
          v-model="searchText"
          labelText="商品名"
          :is-width-full="true"
          :is-enable-clear-button="true"
        />
        <hr class="border-t border-gray-200 dark:border-gray-700" /> -->
        <div>
          <FormInputField
            v-model="itemCode"
            labelText="商品コード"
            :is-width-full="true"
            :is-enable-clear-button="true"
            :error-text="errors.itemCode"
            @blur="validateItemCode"
          />
        </div>
        <div>
          <p
            v-if="hasErrors"
            class="mb-4 text-danger-600 dark:text-danger-500"
          >
            エラーがあります。
          </p>
          <div class="space-x-4">
            <button
              :class="buttonClass('primary', 'md')"
              @click="executeSearch"
            >
              <FontAwesomeIcon
                icon="fa-solid fa-magnifying-glass"
                class="w-4 h-4 mr-2 -ml-1"
              />
              検索
            </button>
            <button
              :class="buttonClass('light', 'md')"
              @click="resetAll"
            >
              クリア
            </button>
          </div>
        </div>
      </div>
    </div>

    <div
      class="mt-12 relative overflow-x-auto"
      :id="listSelectorId"
    >
      <table
        v-if="catalogItems.length > 0"
        class="w-full min-w-[980px] text-sm text-left rtl:text-right text-gray-500 dark:text-gray-400"
      >
        <thead
          class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400"
        >
          <tr>
            <th
              scope="col"
              class="px-6 py-3"
            >
              画像
            </th>
            <th
              scope="col"
              class="px-1 text-center align-middle"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="item_code"
                @changed="changeSort"
              >
                商品コード
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              商品名
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="planning_code"
                @changed="changeSort"
              >
                企画回
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              カタログ
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              ページ
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="slot_area"
                @changed="changeSort"
              >
                コマ数<br />(面積)
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              PDF
            </th>
          </tr>
        </thead>
        <tbody>
          <CatalogItemTableRow
            v-for="citem in catalogItems"
            :key="`${citem.planningCatalogPageId}-${citem.planningCatalogItemId}`"
            :catalog-item="citem"
          />
        </tbody>
      </table>
    </div>
    <PaginationNav
      class="mt-8 md:mt-12"
      :page="page"
      :count="count"
      :total="total"
      :pages="totalPages"
      :current-params="currentParams"
      :base-path="basePath"
      :nav-length="5"
      hash="main-list"
      :edge-nav="true"
    />
  </div>
</template>
