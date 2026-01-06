<script lang="ts">
import { defineComponent, ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import config from '@/configs/config.json'
import { storeToRefs } from 'pinia'
import { useGlobalHeaderStore } from '@/stores/globalHeader'
import { useUserStore } from '@/stores/user'
import { useAuthHandler } from '@/composables/useAuthHandler'
import MainHeaderUserDropdown from '@/components/molecules/MainHeaderUserDropdown.vue'

export default defineComponent({
  components: {
    MainHeaderUserDropdown,
  },

  setup() {
    const siteName = config.site.name

    const route = useRoute()
    const current = computed((): string => route.path)

    const authHandler = useAuthHandler()
    const userStore = useUserStore()
    const { email, isAuth } = storeToRefs(userStore)

    const signOut = authHandler.signOut

    const header = ref<HTMLElement | null>(null)
    const globalHeader = useGlobalHeaderStore()
    const isMenuOpen = computed((): boolean => globalHeader.isMenuOpen)

    // Calculate the height of the menu and set it to the animation
    const setAnimationHeight = (): void => {
      const navbar = document.getElementById('navbar-with-collapse')
      if (!navbar) return

      if (isMenuOpen.value) {
        navbar.style.maxHeight = '0'
        navbar.classList.remove('hidden')
        navbar.classList.add('open')
        navbar.style.maxHeight = `${navbar.scrollHeight}px`
      } else {
        navbar.style.maxHeight = '0'
        navbar.classList.remove('open')
        setTimeout(() => {
          navbar.classList.add('hidden')
          navbar.style.maxHeight = ''
        }, 300)
      }
    }

    watch(isMenuOpen, () => {
      setAnimationHeight()
    })

    const toggleHeaderMenuOpenStatus = () => {
      globalHeader.updateMenuOpenStatus(!isMenuOpen.value)
    }

    const handleClickOutside = (event: MouseEvent) => {
      if (header.value && !header.value.contains(event.target as Node)) {
        globalHeader.updateMenuOpenStatus(false)
      }
    }

    onMounted(async () => {
      nextTick(() => {
        header.value = document.querySelector('#header')
      })
      document.addEventListener('click', handleClickOutside)
    })

    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside)
    })

    return {
      current,
      siteName,
      isAuth,
      email,
      signOut,
      isMenuOpen,
      toggleHeaderMenuOpenStatus,
    }
  },
})
</script>

<template>
  <header id="header">
    <nav class="bg-white border-gray-200 px-4 lg:px-6 py-2.5 dark:bg-gray-800">
      <div class="flex flex-wrap justify-between items-center mx-auto max-w-(--breakpoint-xl)">
        <RouterLink
          to="/"
          class="flex items-center"
        >
          <span class="self-center text-xl font-semibold whitespace-nowrap dark:text-white">
            {{ siteName }}
          </span>
        </RouterLink>
        <div class="flex items-center lg:order-2">
          <MainHeaderUserDropdown
            v-if="isAuth && email"
            :username="email"
            @sign-out="signOut"
          />
          <RouterLink
            v-else
            to="/signin"
            class="text-gray-900 hover:text-white border border-gray-800 hover:bg-gray-900 focus:ring-4 focus:outline-none focus:ring-gray-300 font-medium rounded-base text-sm px-5 py-2.5 text-center me-2 mb-2 dark:border-gray-600 dark:text-gray-400 dark:hover:text-white dark:hover:bg-gray-600 dark:focus:ring-gray-800"
          >
            {{ $t('common.signIn') }}
          </RouterLink>
          <button
            @click="toggleHeaderMenuOpenStatus"
            type="button"
            :class="{ open: isMenuOpen }"
            class="inline-flex items-center p-2 ml-1 text-sm text-gray-500 rounded-base lg:hidden hover:bg-gray-100 focus:outline-hidden focus:ring-2 focus:ring-gray-200 dark:text-gray-400 dark:hover:bg-gray-700 dark:focus:ring-gray-600"
          >
            <span class="sr-only">Open main menu</span>
            <FontAwesomeIcon
              class="w-6 h-6"
              :icon="isMenuOpen ? 'xmark' : 'bars'"
            />
          </button>
        </div>
        <div
          id="navbar-with-collapse"
          class="hidden overflow-hidden transition-all ease-in-out duration-300 justify-between items-center w-full lg:flex lg:w-auto lg:order-1"
        >
          <ul class="flex flex-col mt-4 font-medium lg:flex-row lg:space-x-8 lg:mt-0">
            <li>
              <RouterLink
                to="/"
                class="block py-4 pr-4 pl-3 text-gray-700 border-b border-gray-100 hover:bg-gray-50 lg:hover:bg-transparent lg:border-0 lg:hover:text-primary-700 lg:p-0 dark:text-gray-400 lg:dark:hover:text-white dark:hover:bg-gray-700 dark:hover:text-white lg:dark:hover:bg-transparent dark:border-gray-700"
                exact-active-class="bg-transparent text-primary-700"
              >
                {{ $t('page.top') }}
              </RouterLink>
            </li>
            <li v-if="isAuth">
              <RouterLink
                to="/catalog-items"
                class="block py-4 pr-4 pl-3 text-gray-700 border-b border-gray-100 hover:bg-gray-50 lg:hover:bg-transparent lg:border-0 lg:hover:text-primary-700 lg:p-0 dark:text-gray-400 lg:dark:hover:text-white dark:hover:bg-gray-700 dark:hover:text-white lg:dark:hover:bg-transparent dark:border-gray-700"
                exact-active-class="bg-transparent text-primary-700"
              >
                {{ $t('page.catalogItems') }}
              </RouterLink>
            </li>
            <li>
              <RouterLink
                to="/about"
                class="block py-4 pr-4 pl-3 text-gray-700 border-b border-gray-100 hover:bg-gray-50 lg:hover:bg-transparent lg:border-0 lg:hover:text-primary-700 lg:p-0 dark:text-gray-400 lg:dark:hover:text-white dark:hover:bg-gray-700 dark:hover:text-white lg:dark:hover:bg-transparent dark:border-gray-700"
                exact-active-class="bg-transparent text-primary-700"
              >
                {{ $t('page.about') }}
              </RouterLink>
            </li>
          </ul>
        </div>
      </div>
    </nav>
  </header>
</template>
