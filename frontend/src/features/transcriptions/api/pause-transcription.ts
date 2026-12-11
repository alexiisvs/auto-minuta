import { useMutation, useQueryClient } from '@tanstack/react-query'

import { api } from '@/lib/api-client'
import type { MutationConfig } from '@/lib/react-query'

import type { Transcription } from '../types'

export const pauseTranscription = (transcriptionId: string): Promise<Transcription> =>
  api.post(`/transcriptions/${transcriptionId}/pause`)

type UsePauseTranscriptionOptions = {
  mutationConfig?: MutationConfig<typeof pauseTranscription>
}

export const usePauseTranscription = ({ mutationConfig }: UsePauseTranscriptionOptions = {}) => {
  const queryClient = useQueryClient()
  const { onSuccess, ...restConfig } = mutationConfig ?? {}

  return useMutation({
    ...restConfig,
    mutationFn: pauseTranscription,
    onSuccess: (...args) => {
      queryClient.invalidateQueries({ queryKey: ['transcriptions'] })
      onSuccess?.(...args)
    },
  })
}
