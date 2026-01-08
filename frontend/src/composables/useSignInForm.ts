import type { SignInFormFieldErrors } from '@/types/Common'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { checkEmail } from '@/utils/str'
import { useGlobalLoaderStore } from '@/stores/globalLoader'
import { useUserStore } from '@/stores/user'
import { useAuthHandler } from '@/composables/useAuthHandler'

export function useSignInForm(props: { isAdmin?: boolean }) {
  const router = useRouter()
  const { t } = useI18n()
  const globalLoader = useGlobalLoaderStore()
  const userStore = useUserStore()
  const { signInWithEmailPassword, signInWithGoogle } = useAuthHandler()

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

  // const signInCognito = async () => {}

  const signIn = async () => {
    validateAll()
    if (hasErrors.value) return

    if (props.isAdmin) {
      // await signInCognito()
    } else {
      // await signInFirebase()
      await signInWithEmailPassword({
        email: email.value,
        password: password.value,
        redirectTo: '/',
      })
    }
  }

  return {
    errors,
    hasErrors,
    email,
    password,
    showPassword,
    validateEmail,
    validatePassword,
    signIn,
    signInWithGoogle,
  }
}
