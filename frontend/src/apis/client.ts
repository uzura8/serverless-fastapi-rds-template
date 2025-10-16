import type { ApiParams } from '@/types/Common'
import type { AxiosInstance, AxiosRequestConfig } from 'axios'
import { AxiosHeaders } from 'axios'
import axios from 'axios'
import { getAuth, onIdTokenChanged, type User, type Auth } from 'firebase/auth'
import { config } from '@/configs'

// ==== Axios 設定型を拡張（auth のメタ情報）====
declare module 'axios' {
  export interface AxiosRequestConfig {
    authMode?: 'none' | 'auto' | 'require'
    authScope?: 'user' | 'admin'
    _retry?: boolean // 自動リトライ済みフラグ
  }
}

// ==== トークンキャッシュ + 単一フライト ====
type CachedToken = { value: string; expMs: number }
let cached: CachedToken | null = null
let inflight: Promise<string> | null = null
const SKEW_MS = 2 * 60 * 1000 // 期限の2分以内の場合は更新

let unsubscribe: (() => void) | null = null
export function bindAuthForClient(auth: Auth) {
  if (unsubscribe) unsubscribe?.()
  unsubscribe = onIdTokenChanged(auth, () => {
    cached = null
    inflight = null
  })
}

export function parseJwtExpMs(idToken?: string | null): number | null {
  if (!idToken) return null

  const parts = idToken.split('.')
  if (parts.length < 2 || parts[1] == null) return null

  try {
    const json = decodeBase64Url(parts[1])
    const payload = JSON.parse(json) as { exp?: unknown }
    const exp = typeof payload.exp === 'number' ? payload.exp : Number(payload.exp)
    return Number.isFinite(exp) ? Math.floor(exp * 1000) : null
  } catch {
    return null
  }
}

export function decodeBase64Url(seg: string): string {
  let b64 = seg.replace(/-/g, '+').replace(/_/g, '/')
  const pad = b64.length % 4
  if (pad) b64 += '='.repeat(4 - pad)

  const binary = atob(b64)
  const bytes = new Uint8Array([...binary].map((c) => c.charCodeAt(0)))
  return new TextDecoder().decode(bytes)
}

async function getFreshIdToken(user: User): Promise<string> {
  const now = Date.now()
  // まだ十分に有効
  if (cached && now < cached.expMs - SKEW_MS) return cached.value

  // すでに他が更新中なら待つ
  if (inflight) return inflight

  inflight = (async () => {
    // 期限切れ or 近いときは強制リフレッシュ
    const force = !cached || now >= cached.expMs - SKEW_MS
    const fresh = await user.getIdToken(force)
    const expMs = parseJwtExpMs(fresh) ?? now + 55 * 60 * 1000
    cached = { value: fresh, expMs }
    return fresh
  })()

  try {
    return await inflight
  } finally {
    inflight = null
  }
}

const client: AxiosInstance = axios.create({
  baseURL: config.api.origin + config.api.basePath,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
  // withCredentials: true, // cookie を送信する場合
  responseType: 'json',
})

// ==== リクエスト: 送信前に必ず新鮮トークンを確保 ====
client.interceptors.request.use(async (req) => {
  const mode = req.authMode ?? 'none'
  if (mode === 'none') return req

  const user = getAuth().currentUser
  if (!user) {
    if (mode === 'require') {
      const err = new Error('AUTH_REQUIRED')
      ;(err as any).code = 'ERR_AUTH_REQUIRED'
      return Promise.reject(err)
    }
    return req // auto は未ログインでも送る
  }

  try {
    const idToken = await getFreshIdToken(user) // 期限を見て必要なら更新
    const headerName = 'Authorization'
    const tokenPrefix = 'Bearer'
    const headerValue = [tokenPrefix, idToken].filter(Boolean).join(' ')
    const headers = AxiosHeaders.from(req.headers)
    headers.set(headerName, headerValue)
    req.headers = headers
  } catch (e) {
    if (mode === 'require') return Promise.reject(e)
  }
  return req
})

// ==== レスポンス: 期限切れ等で 401/403 →   一度だけ強制更新してリトライ ====
client.interceptors.response.use(
  (res) => res,
  async (error) => {
    const cfg = error?.config as AxiosRequestConfig | undefined
    const status = error?.response?.status
    const retriable = status === 401 || status === 403
    const u = getAuth().currentUser
    if (
      cfg &&
      retriable &&
      !cfg._retry &&
      (cfg.authMode === 'auto' || cfg.authMode === 'require') &&
      u
    ) {
      cfg._retry = true
      try {
        await u!.getIdToken(true) // 強制リフレッシュして再送
        cached = null
        return client(cfg)
      } catch {
        // 失敗時はそのままエラーを返す
      }
    }
    return Promise.reject(error)
  }
)

const getRequestOption = (
  url: string,
  method: string,
  params: ApiParams | null = null,
  authMode: 'none' | 'auto' | 'require' = 'none'
  // authScope: 'user' | 'admin' = 'user'
) => {
  const paramsCloned = params ? { ...params } : undefined
  const options: AxiosRequestConfig = {
    url,
    method: method.toUpperCase() as AxiosRequestConfig['method'],
    params: paramsCloned,
    authMode,
    // authScope
  }
  return options
}

export { client, getRequestOption }
