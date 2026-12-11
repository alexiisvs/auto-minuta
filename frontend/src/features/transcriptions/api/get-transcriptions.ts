import { queryOptions, useQuery } from '@tanstack/react-query'

import { api } from '@/lib/api-client'

import type { TranscriptionSummary } from '../types'

export const getTranscriptions = (): Promise<TranscriptionSummary[]> => api.get('/transcriptions')

export const getTranscriptionsQueryOptions = () =>
  queryOptions({ queryKey: ['transcriptions'], queryFn: getTranscriptions })

export const useTranscriptions = () => useQuery(getTranscriptionsQueryOptions())
