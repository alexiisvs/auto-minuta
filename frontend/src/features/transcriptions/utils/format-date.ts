const OPTIONS: Intl.DateTimeFormatOptions = {
  day: 'numeric',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
}
const thisYear = new Intl.DateTimeFormat('es', OPTIONS)
const otherYear = new Intl.DateTimeFormat('es', { ...OPTIONS, year: 'numeric' })

/** "21 dic, 14:30"; con el año solo si no es el actual. */
export const formatDate = (isoDate: string) => {
  const date = new Date(isoDate)
  const formatter = date.getFullYear() === new Date().getFullYear() ? thisYear : otherYear
  return formatter.format(date)
}
