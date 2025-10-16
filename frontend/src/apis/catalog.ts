import type { AxiosResponse, AxiosError } from 'axios'
import type { components } from '@/types/api/types'
import { client, getRequestOption } from './client'

type Catalog = components['schemas']['CatalogSchema']

class CatalogApi {
  getList(): Promise<Catalog[]> {
    const uri = 'catalogs'
    const options = getRequestOption(uri, 'get', null, 'auto')
    return new Promise((resolve, reject) => {
      client(options)
        .then((res: AxiosResponse<Catalog[]>) => {
          resolve(res.data)
        })
        .catch((err: AxiosError<{ error: string }>) => {
          reject(err)
        })
    })
  }
}

export default new CatalogApi()
