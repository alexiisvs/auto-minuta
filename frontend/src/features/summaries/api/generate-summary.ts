import { useMutation, useQueryClient } from '@tanstack/react-query'

import { api } from '@/lib/api-client'

import type { Summary } from '../types'

import { getSummaryQueryOptions } from './get-summary'

export const generateSummary = (transcriptionId: string): Promise<Summary> =>
  api.post(`/transcriptions/${transcriptionId}/summary`)

export const useGenerateSummary = (transcriptionId: string) => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => generateSummary(transcriptionId),
    onSuccess: (summary) =>
      queryClient.setQueryData(getSummaryQueryOptions(transcriptionId).queryKey, summary),
  })
}
