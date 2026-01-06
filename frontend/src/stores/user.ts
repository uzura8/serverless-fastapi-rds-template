import type { User, IdTokenResult } from '@firebase/auth'
import type { CustomClaims } from '@/types/User'
import { ref, computed, markRaw } from 'vue'
import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const idTokenResult = ref<IdTokenResult | null>(null)

  const reset = (): void => {
    user.value = null
    idTokenResult.value = null
  }

  const isAuth = computed(() => user.value !== null)

  const email = computed(() => user.value?.email ?? '')

  const userId = computed(() => user.value?.uid ?? '')

  const emailVerified = computed(() => user.value?.emailVerified ?? false)

  const isGoogleUser = computed(
    () => !!user.value?.providerData.some((p) => p.providerId === 'google.com')
  )

  const idToken = computed<string | null>(() => idTokenResult.value?.token ?? null)

  const setUser = (fuser: User | null): void => {
    if (!fuser) return reset()
    user.value = markRaw(fuser)
  }

  const setIdTokenResult = (tokenRes: IdTokenResult | null): void => {
    idTokenResult.value = tokenRes
  }

  const upsertIdTokenResult = (next: IdTokenResult) => {
    // ここで同一トークンならスキップ（重複更新を防止）
    if (idTokenResult.value?.token === next.token) return
    idTokenResult.value = next
  }

  const customClaims = computed<CustomClaims | null>(() => {
    const claims = idTokenResult.value?.claims
    return (claims as CustomClaims) ?? null
  })

  return {
    user,
    idTokenResult,
    idToken,
    isAuth,
    email,
    userId,
    emailVerified,
    isGoogleUser,
    customClaims,
    setUser,
    setIdTokenResult,
    reset,
    upsertIdTokenResult,
  }
})
