import type { Auth, UserCredential, AuthProvider } from '@firebase/auth'
import type { OAuthSignInResult } from '@/types/Account'
import {
  getAuth,
  signInWithEmailAndPassword,
  signInWithPopup,
  GoogleAuthProvider,
  getAdditionalUserInfo,
  signOut,
} from 'firebase/auth'
import { initializeApp } from 'firebase/app'
import { auth } from '@/lib/firebase'
import firebaseConfig from '@/configs/firebase-app-sdk-config.json'

const app = initializeApp(firebaseConfig)

class FirebaseApi {
  signIn(email: string, password: string): Promise<UserCredential> {
    return new Promise((resolve, reject) => {
      signInWithEmailAndPassword(auth, email, password)
        .then((userCredential: UserCredential) => {
          resolve(userCredential)
        })
        .catch((err) => {
          reject(err)
        })
    })
  }

  signInWithOAuthGoogle(): Promise<OAuthSignInResult> {
    return new Promise((resolve, reject) => {
      const provider: AuthProvider = new GoogleAuthProvider()
      signInWithPopup(auth, provider)
        .then((uc: UserCredential) => {
          const info = getAdditionalUserInfo(uc)
          resolve({
            userCredential: uc,
            isNewUser: info?.isNewUser ?? false,
          })
        })
        .catch((err) => {
          reject(err)
        })
    })
  }

  signOut(): Promise<null> {
    return new Promise((resolve, reject) => {
      signOut(auth)
        .then(() => resolve(null))
        .catch((err) => reject(err))
    })
  }
}

export default new FirebaseApi()
