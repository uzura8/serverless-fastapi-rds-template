import type { LocationQueryValue } from 'vue-router'

export function queryToInt(
  q: LocationQueryValue | LocationQueryValue[] | undefined,
  fallback = 1,
): number {
  const v = Array.isArray(q) ? q[0] : q
  const n = Number(v)
  return Number.isInteger(n) && n >= 1 ? n : fallback
}

export function queryToStr(
  q: LocationQueryValue | LocationQueryValue[] | undefined,
  fallback = '',
): string {
  const v = Array.isArray(q) ? q[0] : q
  return typeof v === 'string' ? v : fallback
}
