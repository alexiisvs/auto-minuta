import { useMutation, useQueryClient } from '@tanstack/react-query'

import { api } from '@/lib/api-client'
import type { MutationConfig } from '@/lib/react-query'

import type { Transcription } from '../types'

export const createTranscription = (): Promise<Transcription> => api.post('/transcriptions')

type UseCreateTranscriptionOptions = {
  mutationConfig?: MutationConfig<typeof createTranscription>
}

export const useCreateTranscription = ({ mutationConfig }: UseCreateTranscriptionOptions = {}) => {
  const queryClient = useQueryClient()
  const { onSuccess, ...restConfig } = mutationConfig ?? {}

  return useMutation({
    ...restConfig,
    mutationFn: createTranscription,
    onSuccess: (...args) => {
      queryClient.invalidateQueries({ queryKey: ['transcriptions'] })
      onSuccess?.(...args)
    },
  })
}
