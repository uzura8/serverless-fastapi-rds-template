<script lang="ts">
import type { SignInFormFieldErrors } from '@/types/Common'
import { defineComponent, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { checkEmail } from '@/utils/str'
import { useGlobalLoaderStore } from '@/stores/globalLoader'
import { useUserStore } from '@/stores/user'
import { useAuthHandler } from '@/composables/useAuthHandler'
import { FirebaseApi } from '@/apis'
import { handleError } from '@/utils/error'

export default defineComponent({
  props: {
    isAdmin: {
      type: Boolean,
      default: false,
    },
  },

  setup(props) {
    const router = useRouter()
    const { t } = useI18n()
    const globalLoader = useGlobalLoaderStore()
    const userStore = useUserStore()
    const { signInWithGoogle } = useAuthHandler()

    const errors = ref<SignInFormFieldErrors>({ email: '', password: '' })
    const hasErrors = computed(() => {
      return Object.values(errors.value).some((error) => error)
    })

    const email = ref<string>('')
    const validateEmail = () => {
      errors.value.email = ''
      if (!email.value) {
        errors.value.email = t('msg.inputRequired')
      } else if (!checkEmail(email.value)) {
        errors.value.email = t('msg.inputInvalid')
      }
    }

    const password = ref<string>('')
    const showPassword = ref<boolean>(false)
    const validatePassword = () => {
      errors.value.password = ''
      if (!password.value) {
        errors.value.password = t('msg.inputRequired')
      } else if (password.value.length < 6) {
        errors.value.password = t('msg.atLeastCharacters', { count: 6 })
      }
    }

    const validateAll = () => {
      validateEmail()
      validatePassword()
    }

    const signInFirebase = async () => {
      try {
        globalLoader.updateLoading(true)
        const userCredential = await FirebaseApi.signIn(email.value, password.value)
        userStore.setUser(userCredential.user)
        router.push('/')
      } catch (error) {
        handleError(error)
      } finally {
        globalLoader.updateLoading(false)
      }
    }

    const signInCognito = async () => {
      //const adminUser = useAdminUserStore()
      //globalLoader.updateLoading(true)
      //try {
      //  const user = await AdminAuthApi.signIn(email.value, password.value)
      //  if (!user) throw new Error('Failed to sign in')
      //  adminUser.setUser(user)
      //  globalLoader.updateLoading(false)
      //  router.push('/admin')
      //} catch (error) {
      //  console.error(error)
      //  globalLoader.updateLoading(false)
      //}
    }

    const signIn = async () => {
      validateAll()
      if (hasErrors.value) return

      if (props.isAdmin) {
        await signInCognito()
      } else {
        await signInFirebase()
      }
    }

    return {
      errors,
      hasErrors,
      email,
      validateEmail,
      password,
      showPassword,
      validatePassword,
      signIn,
      signInWithGoogle,
    }
  },
})
</script>

<template>
  <div>
    <div>
      <button
        type="button"
        class="inline-flex w-full text-gray-900 hover:bg-gray-100 bg-white border border-gray-300 focus:outline-none focus:ring-4 focus:ring-gray-200 font-medium rounded-base text-sm px-5 py-2.5 text-center items-center justify-center dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700"
        @click="signInWithGoogle"
      >
        <svg
          class="w-4 h-4"
          xmlns="http://www.w3.org/2000/svg"
          width="24"
          height="24"
          viewBox="0 0 186.69 190.5"
          xmlns:v="https://vecta.io/nano"
        >
          <g transform="translate(1184.583 765.171)">
            <path
              clip-path="none"
              mask="none"
              d="M-1089.333-687.239v36.888h51.262c-2.251 11.863-9.006 21.908-19.137 28.662l30.913 23.986c18.011-16.625 28.402-41.044 28.402-70.052 0-6.754-.606-13.249-1.732-19.483z"
              fill="#4285f4"
            />
            <path
              clip-path="none"
              mask="none"
              d="M-1142.714-651.791l-6.972 5.337-24.679 19.223h0c15.673 31.086 47.796 52.561 85.03 52.561 25.717 0 47.278-8.486 63.038-23.033l-30.913-23.986c-8.486 5.715-19.31 9.179-32.125 9.179-24.765 0-45.806-16.712-53.34-39.226z"
              fill="#34a853"
            />
            <path
              clip-path="none"
              mask="none"
              d="M-1174.365-712.61c-6.494 12.815-10.217 27.276-10.217 42.689s3.723 29.874 10.217 42.689c0 .086 31.693-24.592 31.693-24.592-1.905-5.715-3.031-11.776-3.031-18.098s1.126-12.383 3.031-18.098z"
              fill="#fbbc05"
            />
            <path
              d="M-1089.333-727.244c14.028 0 26.497 4.849 36.455 14.201l27.276-27.276c-16.539-15.413-38.013-24.852-63.731-24.852-37.234 0-69.359 21.388-85.032 52.561l31.692 24.592c7.533-22.514 28.575-39.226 53.34-39.226z"
              fill="#ea4335"
              clip-path="none"
              mask="none"
            />
          </g>
        </svg>
        <span class="ml-2 font-medium">{{ $t('form.signInWithGoogle') }}</span>
      </button>
    </div>
    <!-- <div class="relative inline-flex items-center justify-center w-full">
      <hr class="w-full h-px my-8 bg-gray-200 border-0 dark:bg-gray-700" />
      <span
        class="absolute px-3 font-medium text-gray-900 -translate-x-1/2 bg-white left-1/2 dark:text-white dark:bg-gray-900"
        >or</span
      >
    </div>
    <form class="space-y-10">
      <div>
        <label
          for="email"
          class="block mb-2 text-sm font-medium text-gray-900 dark:text-white"
        >
          {{ $t('common.email') }}
        </label>
        <input
          v-model="email"
          @blur="validateEmail"
          type="email"
          class="bg-gray-50 border border-gray-300 text-gray-900 sm:text-sm rounded-base focus:ring-primary-600 focus:border-primary-600 block w-full p-2.5 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500"
          :class="{ 'border-red-700': errors.email }"
          placeholder="name@example.com"
        />
        <p
          v-if="errors.email"
          class="mt-2 text-sm text-red-700 dark:text-red-700"
        >
          {{ errors.email }}
        </p>
      </div>
      <div>
        <label
          for="password"
          class="block mb-2 text-sm font-medium text-gray-900 dark:text-white"
        >
          {{ $t('common.password') }}
        </label>
        <div class="relative">
          <input
            v-model="password"
            @blur="validatePassword"
            :type="showPassword ? 'text' : 'password'"
            class="bg-gray-50 border border-gray-300 text-gray-900 sm:text-sm rounded-base focus:ring-primary-600 focus:border-primary-600 block w-full p-2.5 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500"
            :class="{ 'border-red-700': errors.password }"
          />
          <a
            @click="showPassword = !showPassword"
            class="absolute inset-y-0 right-0 flex items-center cursor-pointer pr-3 text-primary-600"
          >
            <FontAwesomeIcon
              v-if="!showPassword"
              class="w-5 h-5"
              icon="eye"
            />
            <FontAwesomeIcon
              v-else
              class="w-5 h-5"
              icon="eye-slash"
            />
          </a>
        </div>
        <p
          v-if="errors.password"
          class="mt-2 text-sm text-red-600 dark:text-red-400"
        >
          {{ errors.password }}
        </p>
      </div>
      <button
        @click="signIn"
        :disabled="hasErrors"
        type="button"
        class="w-full text-white bg-primary-600 hover:bg-primary-700 focus:ring-4 focus:outline-none focus:ring-primary-300 font-medium rounded-base text-sm px-5 py-2.5 text-center dark:bg-primary-600 dark:hover:bg-primary-700 dark:focus:ring-primary-800 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {{ $t('common.signIn') }}
      </button>
    </form> -->
  </div>
</template>
