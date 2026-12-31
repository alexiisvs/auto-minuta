/** 45 → "45 s"; 720 → "12 min"; 3900 → "1 h 5 min". */
export const formatDuration = (seconds: number) => {
  if (seconds < 60) return `${Math.floor(seconds)} s`
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes} min`
  return `${Math.floor(minutes / 60)} h ${minutes % 60} min`
}
