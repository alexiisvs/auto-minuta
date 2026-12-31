import { createBrowserRouter, RouterProvider } from 'react-router'

const router = createBrowserRouter([
  {
    path: '/',
    lazy: async () => ({ Component: (await import('@/app/routes/root')).RootRoute }),
    children: [
      { index: true, element: null }, // la grabadora vive en RootRoute
      {
        path: 'grabaciones',
        lazy: async () => ({ Component: (await import('@/app/routes/transcriptions')).TranscriptionsRoute }),
      },
      {
        path: 'grabaciones/:transcriptionId',
        lazy: async () => ({ Component: (await import('@/app/routes/transcription')).TranscriptionRoute }),
      },
      {
        path: 'configuracion',
        lazy: async () => ({ Component: (await import('@/app/routes/settings')).SettingsRoute }),
      },
      {
        path: '*',
        lazy: async () => ({ Component: (await import('@/app/routes/not-found')).NotFoundRoute }),
      },
    ],
  },
  {
    path: '/login',
    lazy: async () => ({ Component: (await import('@/app/routes/login')).LoginRoute }),
  },
  {
    path: '/register',
    lazy: async () => ({ Component: (await import('@/app/routes/register')).RegisterRoute }),
  },
])

export const AppRouter = () => <RouterProvider router={router} />
