import { queryOptions, useQuery } from '@tanstack/react-query'

import { api } from '@/lib/api-client'

import type { Transcription } from '../types'

export const getTranscription = (transcriptionId: string): Promise<Transcription> =>
  api.get(`/transcriptions/${transcriptionId}`)

export const getTranscriptionQueryOptions = (transcriptionId: string) =>
  queryOptions({
    queryKey: ['transcriptions', transcriptionId],
    queryFn: () => getTranscription(transcriptionId),
  })

export const useTranscription = (transcriptionId: string) =>
  useQuery(getTranscriptionQueryOptions(transcriptionId))
