import { queryOptions, useQuery } from '@tanstack/react-query'

import { api } from '@/lib/api-client'

import type { AppConfig } from '../types'

export const getAppConfig = (): Promise<AppConfig> => api.get('/config')

export const getAppConfigQueryOptions = () =>
  queryOptions({ queryKey: ['app-config'], queryFn: getAppConfig, staleTime: Infinity })

export const useAppConfig = () => useQuery(getAppConfigQueryOptions())
