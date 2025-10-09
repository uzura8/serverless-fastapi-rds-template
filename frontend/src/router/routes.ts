import type { RouteRecordRaw } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'
//import AdminLayout from '@/layouts/AdminLayout.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'TopPage',
        meta: { columns: 1, requiresAuth: true },
        component: () => import('@/views/TopPage.vue'),
      },
      {
        path: '/catalog-items',
        name: 'CatalogItemsPage',
        meta: { columns: 1, requiresAuth: true, waitForContent: true },
        component: () => import('@/views/CatalogItemsPage.vue'),
      },
      {
        path: '/about',
        name: 'AboutPage',
        component: () => import('@/views/AboutPage.vue'),
      },
      {
        path: '/signin',
        name: 'SignInPage',
        meta: { columns: 1 },
        component: () => import('@/views/SignInPage.vue'),
      },
    ],
  },
  //{
  //  path: '/admin',
  //  component: AdminLayout,
  //  children: [],
  //},
  {
    path: '/:catchAll(.*)*',
    component: () => import('@/views/NotFound.vue'),
  },
]

export default routes
