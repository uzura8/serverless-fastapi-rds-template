export const GET_PLANNINGS_OP_ID = 'get_plannings_api_v1_planning_get' as const
export type GetPlanningsOpId = typeof GET_PLANNINGS_OP_ID
export type GetPlanningsQuery = operations[GetPlanningsOpId]['parameters']['query']

export const GET_CATALOG_ITEMS_OP_ID =
  'get_planning_catalog_page_items_api_v1_catalog_items_get' as const
export type GetCatalogItemsOpId = typeof GET_CATALOG_ITEMS_OP_ID
export type GetCatalogItemsQuery = operations[GetCatalogItemsOpId]['parameters']['query']
