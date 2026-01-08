import type { SelectOption, Order } from '@/types/Common'
import type { GetCatalogItemsQuery } from '@/types/api/Common'
import type { components } from '@/types/api/types'
import { computed, onBeforeMount, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useGlobalLoaderStore } from '@/stores/globalLoader.js'
import { PlanningApi, CatalogApi, CatalogItemApi } from '@/apis'
import { isValidPlanningCode } from '@/utils/service'
import { queryToInt, queryToStr } from '@/utils/router'
import config from '@/configs/config.json'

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

export function useCatalogItemList(options?: {
  listSelectorId?: string
  defaultSort?: string
  defaultOrder?: Order
}) {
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
    page,
    count,
    total,
    totalPages,
    currentParams,
    sort,
    order,
    changeSort,
  }
}
