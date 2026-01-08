import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { type UserCredential } from 'firebase/auth'
import { auth } from '@/lib/firebase'
import { useGlobalLoaderStore } from '@/stores/globalLoader'
import { useUserStore } from '@/stores/user'
import { FirebaseApi } from '@/apis'
import { handleError } from '@/utils/error'
import config from '@/configs/config.json'
import { notify } from '@/utils/toast'

export function useAuthHandler() {
  const router = useRouter()
  const globalLoader = useGlobalLoaderStore()
  const userStore = useUserStore()
  const { t } = useI18n()

  const authBusy = ref(false)

  async function setMemberStore(
    cred: UserCredential,
    forceClaims = false // claims を即時使う時だけ true
  ) {
    const u = cred.user

    // 1) UI 即時反映
    userStore.setUser(u)

    // 2) トークン/claims を取得してストアへ（onIdTokenChanged 非依存化）
    if (forceClaims) {
      forceRefreshAuthState(true)
    } else {
      const idTokenResult = await u.getIdTokenResult()
      userStore.upsertIdTokenResult(idTokenResult) // Store 側で重複更新を防止
    }

    // 3) 既存会員ならアプリ用プロフィールを取得
    // if (isSetMemberStore) {
    //   try {
    //     // Axios で Bearer 自動付与しているなら引数不要
    //     const m = await MemberAccountApi.getOne()
    //     if (m) memberStore.setMemberData(m)
    //   } catch (e) {
    //     // ここは非致命（未登録など）なので静かに処理
    //     handleError(e, true, '', [], '', true)
    //   }
    // }
  }

  /** 強制リフレッシュ（claims を即時使う画面遷移の直前など） */
  async function forceRefreshAuthState(updateStore = true) {
    const u = auth.currentUser
    if (!u) return
    await u.getIdToken(true) // ここで onIdTokenChanged があれば発火

    if (updateStore) {
      const res = await u.getIdTokenResult()
      userStore.upsertIdTokenResult(res) // Store 側で重複更新を防止
    }
  }

  function assertAllowedDomain(email: string) {
    const domain = (email || '').split('@')[1] || ''
    const allowed = config.firebase.allowedDomains as readonly string[]
    return allowed.includes(domain)
  }

  async function signInWithEmailPassword(args: {
    email: string
    password: string
    redirectTo?: string
    forceClaims?: boolean
  }) {
    if (authBusy.value) return
    authBusy.value = true
    globalLoader.updateLoading(true)

    try {
      const { email, password, redirectTo = '/', forceClaims = false } = args
      const cred = await FirebaseApi.signIn(email, password)

      // ドメイン制限を email/password にも適用したいなら
      if (!assertAllowedDomain(cred.user.email || '')) {
        await FirebaseApi.signOut()
        userStore.reset()
        notify(t('msg.emailDomainNotAllowed'), 'error')
        return
      }

      await setMemberStore(cred, forceClaims)
      await router.push(redirectTo)
    } catch (e) {
      handleError(e, false, 'signInWithEmailPassword')
    } finally {
      globalLoader.updateLoading(false)
      authBusy.value = false
    }
  }

  async function signInWithGoogle() {
    if (authBusy.value) return
    authBusy.value = true
    globalLoader.updateLoading(true)
    try {
      const { userCredential, isNewUser } = await FirebaseApi.signInWithOAuthGoogle()
      const domain: string = (userCredential?.user.email || '').split('@')[1] || ''
      const allowed = config.firebase.allowedDomains as readonly string[]
      if (!allowed.includes(domain)) {
        await FirebaseApi.signOut()
        userStore.reset()
        notify(t('msg.emailDomainNotAllowed'), 'error')
        return
      } else {
        userStore.setUser(userCredential.user)
        router.push('/')
      }

      await setMemberStore(userCredential, !isNewUser)
      await router.push(isNewUser ? '/' : '/') // 飛び先を変える場合はここを変更
    } catch (e) {
      handleError(e, false, 'signIn')
    } finally {
      globalLoader.updateLoading(false)
      authBusy.value = false
    }
  }

  const signOut = async (isHandleLoading = true) => {
    try {
      if (isHandleLoading) globalLoader.updateLoading(true)
      await FirebaseApi.signOut()
      userStore.reset()
      router.push('/signin')
    } catch (error) {
      console.error('Error signing out:', error)
      handleError(error, false, 'signOut')
    } finally {
      if (isHandleLoading) globalLoader.updateLoading(false)
    }
  }

  return {
    authBusy,
    signInWithEmailPassword,
    signInWithGoogle,
    signOut,
    forceRefreshAuthState,
  }
}
