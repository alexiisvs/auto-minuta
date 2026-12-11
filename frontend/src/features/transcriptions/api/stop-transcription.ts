import { useMutation, useQueryClient } from '@tanstack/react-query'

import { api } from '@/lib/api-client'
import type { MutationConfig } from '@/lib/react-query'

import type { Transcription } from '../types'

export const stopTranscription = (transcriptionId: string): Promise<Transcription> =>
  api.post(`/transcriptions/${transcriptionId}/stop`)

type UseStopTranscriptionOptions = {
  mutationConfig?: MutationConfig<typeof stopTranscription>
}

export const useStopTranscription = ({ mutationConfig }: UseStopTranscriptionOptions = {}) => {
  const queryClient = useQueryClient()
  const { onSuccess, ...restConfig } = mutationConfig ?? {}

  return useMutation({
    ...restConfig,
    mutationFn: stopTranscription,
    onSuccess: (...args) => {
      queryClient.invalidateQueries({ queryKey: ['transcriptions'] })
      onSuccess?.(...args)
    },
  })
}
