import { createBrowserRouter, RouterProvider } from 'react-router'

const router = createBrowserRouter([
  {
    path: '/',
    lazy: async () => ({ Component: (await import('@/app/routes/recorder')).RecorderRoute }),
  },
  {
    path: '*',
    lazy: async () => ({ Component: (await import('@/app/routes/not-found')).NotFoundRoute }),
  },
])

export const AppRouter = () => <RouterProvider router={router} />
