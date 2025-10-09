import type { Plan } from "@/types/User";

export interface CustomClaims {
  [key: string]: any;
}

export interface VerifyTokenResponse {
  uid: string;
  customToken: string;
  email: string;
  emailVerified: boolean;
}
