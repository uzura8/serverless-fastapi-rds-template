import type { ApiErrorResponseBody } from '@/types/Common'
import { reactive, readonly } from 'vue'

interface State {
  error: ApiErrorResponseBody | null
}

const state: State = reactive({
  error: null,
})

const setError = (error: ApiErrorResponseBody): void => {
  state.error = error
}

const clearError = (): void => {
  state.error = null
}

export default {
  state: readonly(state),
  setError,
  clearError,
}
