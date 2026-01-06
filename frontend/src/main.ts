import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createHead } from '@unhead/vue/client'
import App from './App.vue'
import router from './router'
import i18n from './i18n'
import Vue3Sanitize from 'vue-3-sanitize'

import FontAwesomeIcon from './fontawesome'

import './assets/main.css'
import 'vue3-toastify/dist/index.css' // For toastify

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(i18n)
const head = createHead()
app.use(head)
app.use(Vue3Sanitize, {
  allowedTags: ['br', 'a'],
  allowedAttributes: {
    a: ['class', 'href', 'target', 'rel', 'title'],
  },
})
app.component('FontAwesomeIcon', FontAwesomeIcon)
app.mount('#app')
