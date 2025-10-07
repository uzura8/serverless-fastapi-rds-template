export function isValidPlanningCode(str: string): boolean {
  const m = str.match(/^(\d{4})(\d{2})(\d{2})$/)
  if (!m) return false

  const [, year, month, rr] = m
  const mm = Number.parseInt(month ?? '', 10)
  const num = Number.parseInt(rr ?? '', 10)

  if (mm < 1 || mm > 12) return false
  return [10, 20, 30, 40, 50].includes(num)
}
