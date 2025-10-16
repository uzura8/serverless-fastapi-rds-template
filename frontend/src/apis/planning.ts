import type { AxiosResponse, AxiosError } from 'axios'
import type { components } from '@/types/api/types'
import type { GetPlanningsQuery } from '@/types/api/Common'
import { client, getRequestOption } from './client'

type Planning = components['schemas']['PlanningSchema']

class PlanningApi {
  getList(params: GetPlanningsQuery = {}): Promise<Planning[]> {
    const uri = 'plannings'
    const options = getRequestOption(uri, 'get', params, 'auto')
    return new Promise((resolve, reject) => {
      client(options)
        .then((res: AxiosResponse<Planning[]>) => {
          resolve(res.data)
        })
        .catch((err: AxiosError<{ error: string }>) => {
          reject(err)
        })
    })
  }
}

export default new PlanningApi()
