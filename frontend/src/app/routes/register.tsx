import { Link } from 'react-router'

import { AuthLayout } from '@/components/layouts/auth-layout'
import { RegisterForm } from '@/features/auth/components/register-form'

export const RegisterRoute = () => (
  <AuthLayout title="Crear cuenta">
    <RegisterForm />
    <p className="text-sm text-slate-600">
      ¿Ya tienes cuenta?{' '}
      <Link to="/login" className="font-medium text-indigo-700 hover:text-indigo-900">
        Inicia sesión
      </Link>
    </p>
  </AuthLayout>
)
