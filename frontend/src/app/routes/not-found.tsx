import { Link } from 'react-router'

import { MainLayout } from '@/components/layouts/main-layout'

export const NotFoundRoute = () => (
  <MainLayout>
    <div className="flex flex-1 flex-col items-center justify-center gap-2">
      <h2 className="text-lg font-semibold">Página no encontrada</h2>
      <Link to="/" className="text-sm text-slate-600 underline">
        Volver al inicio
      </Link>
    </div>
  </MainLayout>
)
