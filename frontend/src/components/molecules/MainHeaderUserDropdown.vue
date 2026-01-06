<script lang="ts">
import { defineComponent, onMounted } from 'vue'
import { initFlowbite } from 'flowbite'

export default defineComponent({
  components: {},

  emits: ['sign-out'],

  props: {
    username: {
      type: String,
      required: true,
    },
  },

  setup(_, context) {
    const signOut = async () => {
      context.emit('sign-out')
    }

    onMounted(async () => {
      initFlowbite()
    })

    return {
      signOut,
    }
  },
})
</script>

<template>
  <button
    type="button"
    id="user-menu-button"
    aria-expanded="false"
    data-dropdown-toggle="user-dropdown"
    data-dropdown-placement="bottom"
    class="max-w-48 inline-flex items-center gap-2 text-gray-500 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-200 font-medium rounded-base text-base px-3 py-2 mr-2 mb-2 mt-2 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700"
  >
    <FontAwesomeIcon
      class="w-6 h-6 shrink-0"
      icon="circle-user"
    />

    <span class="truncate leading-6">{{ username }}</span>
  </button>
  <!-- Dropdown menu -->
  <div
    class="hidden z-50 my-1 text-base list-none bg-white divide-y divide-gray-100 rounded-base shadow-sm dark:bg-gray-700 dark:divide-gray-600"
    id="user-dropdown"
  >
    <div class="px-4 py-3">
      <span class="block text-sm text-gray-600 dark:text-white">{{ username }}</span>
    </div>
    <ul
      class="py-2"
      aria-labelledby="user-menu-button"
    >
      <li>
        <a
          href="#"
          class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 dark:text-gray-200 dark:hover:text-white"
        >
          {{ $t('page.settings') }}
        </a>
      </li>
      <li>
        <button
          type="button"
          class="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 dark:text-gray-200 dark:hover:text-white"
          @click="signOut"
        >
          {{ $t('common.signOut') }}
        </button>
      </li>
    </ul>
  </div>
</template>
