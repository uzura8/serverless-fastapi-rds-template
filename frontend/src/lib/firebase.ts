import { initializeApp } from 'firebase/app'
import { getAuth, onIdTokenChanged, getIdTokenResult, type IdTokenResult } from 'firebase/auth'
import { useUserStore } from '@/stores/user'
import { bindAuthForClient } from '@/apis/client'
import firebaseConfig from '@/configs/firebase-app-sdk-config.json'

const app = initializeApp(firebaseConfig)
export const auth = getAuth(app)

bindAuthForClient(auth)

let initPromise: Promise<void> | null = null
let lastToken: string | null = null

export function initAuthOnce(): Promise<void> {
  if (initPromise) return initPromise
  const userStore = useUserStore()

  initPromise = new Promise<void>((resolve) => {
    let resolved = false

    onIdTokenChanged(auth, async (user) => {
      if (!user) {
        lastToken = null
        userStore.reset()
        if (!resolved) {
          resolved = true
          resolve()
        }
        return
      }
      userStore.setUser(user)

      const tokenRes: IdTokenResult = await getIdTokenResult(user, false)
      if (tokenRes.token !== lastToken) {
        // トークンが変わったときだけ更新
        lastToken = tokenRes.token
        userStore.setIdTokenResult(tokenRes)
      }
      if (!resolved) {
        resolved = true
        resolve()
      }
    })
  })

  return initPromise
}
