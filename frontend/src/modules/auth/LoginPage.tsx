import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { FlaskConical, Eye, EyeOff, KeyRound } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../../context/AuthContext'
import LoadingSpinner from '../../components/ui/LoadingSpinner'

const loginSchema = z.object({
  email: z.string().email('Enter a valid email address.'),
  password: z.string().min(1, 'Password is required.'),
})

type LoginFormData = z.infer<typeof loginSchema>

const DEMO_PASSWORD = 'LabTrack@2026!'

const DEMO_ACCOUNTS = [
  { role: 'Super Admin', email: 'superadmin@labtrack.local' },
  { role: 'Laboratory Admin', email: 'labadmin@labtrack.local' },
  { role: 'Receptionist', email: 'reception@labtrack.local' },
  { role: 'Phlebotomist', email: 'phlebotomist@labtrack.local' },
  { role: 'Laboratory Technician', email: 'technician@labtrack.local' },
  { role: 'Pathologist', email: 'pathologist@labtrack.local' },
  { role: 'Accountant', email: 'accountant@labtrack.local' },
  { role: 'Inventory Manager', email: 'inventory@labtrack.local' },
]

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [showPassword, setShowPassword] = useState(false)
  const from = (location.state as { from?: { pathname: string } })?.from?.pathname || '/dashboard'

  const {
    register,
    handleSubmit,
    setValue,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormData>({ resolver: zodResolver(loginSchema) })

  const handleUseDemoAccount = (email: string) => {
    setValue('email', email, { shouldValidate: true })
    setValue('password', DEMO_PASSWORD, { shouldValidate: true })
    toast.success(`Filled credentials for ${email}`)
  }

  const onSubmit = async (data: LoginFormData) => {
    try {
      await login(data.email, data.password)
      toast.success('Welcome to LabTrack.')
      navigate(from, { replace: true })
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: { email?: string[]; password?: string[] } } } }
      const detail = error?.response?.data?.detail
      if (detail?.email) {
        setError('email', { message: detail.email[0] })
      } else if (detail?.password) {
        setError('password', { message: detail.password[0] })
      } else {
        toast.error('Invalid credentials. Please try again.')
      }
    }
  }

  return (
    <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4 py-8">
      <div className="w-full max-w-4xl">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-primary-600 rounded-xl mb-4">
            <FlaskConical size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-neutral-900">LabTrack</h1>
          <p className="text-sm text-neutral-500 mt-1">Diagnostic Laboratory Management System</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Form card */}
          <div className="card p-8 lg:col-span-5">
            <h2 className="text-lg font-semibold text-neutral-900 mb-6">Sign in to your account</h2>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
              <div>
                <label className="form-label" htmlFor="email">Email address</label>
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  className={`form-input ${errors.email ? 'border-danger-500' : ''}`}
                  placeholder="you@example.com"
                  {...register('email')}
                />
                {errors.email && <p className="form-error">{errors.email.message}</p>}
              </div>

              <div>
                <label className="form-label" htmlFor="password">Password</label>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="current-password"
                    className={`form-input pr-10 ${errors.password ? 'border-danger-500' : ''}`}
                    placeholder="Your password"
                    {...register('password')}
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400 hover:text-neutral-600"
                    onClick={() => setShowPassword((v) => !v)}
                    tabIndex={-1}
                  >
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                {errors.password && <p className="form-error">{errors.password.message}</p>}
              </div>

              <div className="flex items-center justify-end">
                <Link
                  to="/forgot-password"
                  className="text-xs text-primary-600 hover:text-primary-700"
                >
                  Forgot password?
                </Link>
              </div>

              <button
                type="submit"
                className="btn-primary w-full btn-lg"
                disabled={isSubmitting}
              >
                {isSubmitting ? (
                  <>
                    <LoadingSpinner size="sm" />
                    Signing in...
                  </>
                ) : (
                  'Sign in'
                )}
              </button>
            </form>

            <p className="text-center text-sm text-neutral-500 mt-6">
              New patient?{' '}
              <Link to="/register" className="text-primary-600 hover:text-primary-700 font-medium">
                Create an account
              </Link>
            </p>
          </div>

          {/* Demo credentials card */}
          <div className="card p-6 lg:col-span-7">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <KeyRound size={18} className="text-primary-600" />
                <h2 className="text-base font-semibold text-neutral-900">Demo Login Credentials</h2>
              </div>
              <span className="badge badge-blue font-mono text-xs">{DEMO_PASSWORD}</span>
            </div>
            <p className="text-xs text-neutral-500 mb-4">
              All seeded accounts use the password <code className="font-mono font-semibold text-neutral-800">{DEMO_PASSWORD}</code>. Click <strong>Use</strong> on any role to fill the sign-in form.
            </p>

            <div className="overflow-x-auto border border-neutral-200 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-neutral-50 border-b border-neutral-200 text-neutral-600">
                  <tr>
                    <th className="py-2.5 px-3 font-semibold">Role</th>
                    <th className="py-2.5 px-3 font-semibold">Email</th>
                    <th className="py-2.5 px-3 font-semibold">Password</th>
                    <th className="py-2.5 px-3 text-right font-semibold">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-neutral-100">
                  {DEMO_ACCOUNTS.map((account) => (
                    <tr key={account.email} className="hover:bg-neutral-50">
                      <td className="py-2.5 px-3 font-medium text-neutral-900 whitespace-nowrap">
                        {account.role}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-neutral-700 whitespace-nowrap">
                        {account.email}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-neutral-500 whitespace-nowrap">
                        {DEMO_PASSWORD}
                      </td>
                      <td className="py-2.5 px-3 text-right whitespace-nowrap">
                        <button
                          type="button"
                          onClick={() => handleUseDemoAccount(account.email)}
                          className="btn-secondary btn-sm text-xs py-1 px-2.5"
                        >
                          Use
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <p className="text-center text-xs text-neutral-400 mt-6">
          Contact your laboratory administrator if you cannot access your account.
        </p>
      </div>
    </div>
  )
}
