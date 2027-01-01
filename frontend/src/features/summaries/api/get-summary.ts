import { queryOptions, useQuery } from '@tanstack/react-query'

import { api } from '@/lib/api-client'

import type { Summary } from '../types'

const POLLING_INTERVAL_MS = 3000

/** null = todavía no se ha pedido un resumen. */
export const getSummary = (transcriptionId: string): Promise<Summary | null> =>
  api.get(`/transcriptions/${transcriptionId}/summary`)

export const getSummaryQueryOptions = (transcriptionId: string) =>
  queryOptions({
    queryKey: ['summaries', transcriptionId],
    queryFn: () => getSummary(transcriptionId),
    // Se genera en segundo plano: mientras tanto se consulta el avance.
    refetchInterval: (query) => (query.state.data?.status === 'pending' ? POLLING_INTERVAL_MS : false),
  })

export const useSummary = (transcriptionId: string) => useQuery(getSummaryQueryOptions(transcriptionId))
