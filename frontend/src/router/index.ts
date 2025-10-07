import type { RouterScrollBehavior, RouteLocationNormalized, NavigationGuardNext } from 'vue-router'
import { createRouter, createWebHistory } from 'vue-router'
import { useGlobalHeaderStore } from '@/stores/globalHeader'
import routes from './routes'

function waitForEvent(name: string, timeout = 3000) {
  return new Promise<void>((resolve) => {
    const done = () => {
      window.removeEventListener(name, done)
      resolve()
    }
    window.addEventListener(name, done, { once: true })
    setTimeout(done, timeout) // フォールバック
  })
}

const scrollBehavior: RouterScrollBehavior = async (to, _from, savedPosition) => {
  const keepPosition =
    typeof window !== 'undefined' && !!(history.state && (history.state as any).keepPosition)

  if (to.hash) {
    if (to.meta?.waitForContent) {
      await waitForEvent('content:ready', 5000)
      await new Promise((r) => requestAnimationFrame(r)) // DOM 反映の安定化（念のため）
      return { el: to.hash, behavior: 'smooth' }
    }

    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          el: to.hash,
          behavior: 'smooth',
        })
      }, 500)
    })
  }

  if (savedPosition || keepPosition) {
    return new Promise((resolve) => {
      setTimeout(() => {
        //savedPosition.behavior = 'smooth'
        resolve(savedPosition ? savedPosition : false)
      }, 500)
    })
  }

  return { left: 0, top: 0 }
}

const router = createRouter({
  routes,
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior,
})

router.beforeEach(
  (_to: RouteLocationNormalized, _from: RouteLocationNormalized, next: NavigationGuardNext) => {
    const globalHeader = useGlobalHeaderStore()
    globalHeader.updateMenuOpenStatus(false)
    next()
  },
)

export default router
