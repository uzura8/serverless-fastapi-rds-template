import type { AxiosResponse, AxiosError } from 'axios'
import type { components } from '@/types/api/types'
import type { GetCatalogItemsQuery } from '@/types/api/Common'
import { client, getRequestOption } from './client'

type GetCatalogItemsResponse =
  components['schemas']['Page_TypeVar_Customized_CatalogPageItemSchema_']

class CatalogItemApi {
  getList(params: GetCatalogItemsQuery = {}): Promise<GetCatalogItemsResponse> {
    const uri = 'catalog-items'
    const options = getRequestOption(uri, 'get', params, 'auto')
    return new Promise((resolve, reject) => {
      client(options)
        .then((res: AxiosResponse<GetCatalogItemsResponse>) => {
          resolve(res.data)
        })
        .catch((err: AxiosError<{ error: string }>) => {
          reject(err)
        })
    })
  }
}

export default new CatalogItemApi()
