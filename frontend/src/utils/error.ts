import type { AxiosError } from 'axios'
import type { ApiErrorResponseBody } from '@/types/Common'
import { FirebaseError } from 'firebase/app'
import EventBus from '@/eventBus'
import i18n from '@/i18n'
import { notify } from '@/utils/toast'

interface ErrorMessage {
  status: number
  message: string
}

export function handleError(
  error: any,
  isShowToast = true,
  authMethod = '',
  errorMessages: ErrorMessage[] = [],
  forceMessage = '',
  isSkip404Error = false
): string {
  console.error('apiError', error)
  let message = ''
  if (authMethod) {
    message = getAuthErrorMessage(error, authMethod)
  } else {
    const apiError = error as AxiosError
    if (!apiError.response) {
      EventBus.setError({
        errorCode: 'NETWORK_ERROR',
      })
      return ''
    }

    const { status, data } = apiError.response
    const body = data as ApiErrorResponseBody

    if (status === 401) {
      EventBus.setError({
        errorCode: 'UNAUTHORIZED',
      })
      return ''
    } else if (status === 429) {
      EventBus.setError(body)
      return ''
    } else if (status === 404 && isSkip404Error) {
      return ''
    } else {
      if (forceMessage) {
        message = forceMessage
      } else if (body.errorCode) {
        message = i18n.global.t(`errorCodes.${body.errorCode}`) || body.message || ''
      } else if (errorMessages) {
        errorMessages.forEach((errorMessage) => {
          if (status === errorMessage.status) {
            message = errorMessage.message
          }
        })
      }
      if (!message) {
        message = getErrorMessageByStatusCode(status || 0)
      }
    }
  }
  if (isShowToast) notify(message, 'error')
  return message
}

export function getAuthErrorMessage(error: any, method: string): string {
  const allowedMethods = [
    'signIn',
    'signUp',
    'signOut',
    'passwordReset',
    'sendVerifyMail',
    'changePassword',
    'changeEmail',
    'reauthenticate',
  ]
  if (!method || !allowedMethods.includes(method)) {
    method = 'authProcessFailed'
  }
  const errorMsgKey = `msg.${method}Failed`
  if (error instanceof FirebaseError) {
    const i18nKey = convFirebaseErrorCodeToI18nKey(error.code, method)
    return i18n.global.t(i18nKey)
  } else {
    return i18n.global.t(errorMsgKey)
  }
}

export function getErrorMessageByStatusCode(statusCode: number) {
  let message = ''
  switch (statusCode) {
    case 400:
      message = i18n.global.t('error.400')
      break
    case 401:
      message = i18n.global.t('error.401')
      break
    case 403:
      message = i18n.global.t('error.403')
      break
    case 404:
      message = i18n.global.t('error.404')
      break
    case 500:
      message = i18n.global.t('error.500')
      break
    case 503:
      message = i18n.global.t('error.503')
      break
    default:
      message = i18n.global.t('msg.errorOccurred')
      break
  }
  return message
}

export function convFirebaseErrorCodeToI18nKey(code: string, method = ''): string {
  let i18nKey = ''
  switch (code) {
    //case 'auth/cancelled-popup-request':
    //case 'auth/popup-closed-by-user':
    //   return null;
    case 'auth/invalid-credential':
      i18nKey = 'msg.emailOrPasswordsDoNotMatchOurRecords'
      break
    case 'auth/email-already-in-use':
      if (method === 'signUp') {
        i18nKey = 'msg.emailIsAlreadyInUse'
      } else {
        i18nKey = 'msg.emailOrPasswordsDoNotMatchOurRecords'
      }
      break
    case 'auth/invalid-email':
      i18nKey = 'msg.emailIsNotValid'
      break
    case 'auth/user-disabled':
      i18nKey = 'msg.serviceUnavailable'
      break
    case 'auth/user-not-found':
      i18nKey = 'msg.emailOrPasswordsDoNotMatchOurRecords'
      break
    case 'auth/user-mismatch':
      i18nKey = 'msg.authUserMismatch'
      // if (method === 'signin/popup') {
      //   return '認証されているユーザーと異なるアカウントが選択されました'
      // } else {
      //   i18nKey = 'msg["Email or passwords do not match our records"]'
      // }
      break
    case 'auth/weak-password':
      i18nKey = 'msg["Password must be at least 8 characters"]'
      break
    case 'auth/wrong-password':
      i18nKey = 'msg.emailOrPasswordsDoNotMatchOurRecords'
      break
    case 'auth/credential-already-in-use':
      i18nKey = 'msg.credentialAlreadyInUse'
      break
    case 'auth/popup-blocked':
      i18nKey = 'msg.popupBlocked'
      break
    //case 'auth/operation-not-supported-in-this-environment':
    //case 'auth/auth-domain-config-required':
    //case 'auth/operation-not-allowed':
    //case 'auth/unauthorized-domain':
    //  return '現在この認証方法はご利用頂けません';
    case 'auth/requires-recent-login':
      i18nKey = 'msg.requiresRecentLogin'
      break
    default:
      if (method === 'signIn') {
        i18nKey = 'msg.signInFailed'
      } else {
        i18nKey = 'msg.errorOccurred'
      }
  }
  return i18nKey
}
