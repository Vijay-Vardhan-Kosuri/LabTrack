import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { FlaskConical } from 'lucide-react'
import toast from 'react-hot-toast'
import { authApi } from '../../api/auth'
import LoadingSpinner from '../../components/ui/LoadingSpinner'

const registerSchema = z
  .object({
    first_name: z.string().min(1, 'First name is required.'),
    last_name: z.string().min(1, 'Last name is required.'),
    email: z.string().email('Enter a valid email address.'),
    phone: z.string().min(10, 'Enter a valid phone number.'),
    password: z.string().min(10, 'Password must be at least 10 characters.'),
    confirm_password: z.string(),
  })
  .refine((d) => d.password === d.confirm_password, {
    message: 'Passwords do not match.',
    path: ['confirm_password'],
  })

type RegisterFormData = z.infer<typeof registerSchema>

export default function RegisterPage() {
  const navigate = useNavigate()
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormData>({ resolver: zodResolver(registerSchema) })

  const onSubmit = async (data: RegisterFormData) => {
    try {
      await authApi.register(data)
      toast.success('Account created. Please check your email to verify your address.')
      navigate('/login')
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: Record<string, string[]> } } }
      const detail = error?.response?.data?.detail
      if (detail?.email) toast.error(detail.email[0])
      else toast.error('Registration failed. Please try again.')
    }
  }

  return (
    <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-primary-600 rounded-xl mb-4">
            <FlaskConical size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-neutral-900">LabTrack</h1>
          <p className="text-sm text-neutral-500 mt-1">Create your patient account</p>
        </div>

        <div className="card p-8">
          <h2 className="text-lg font-semibold text-neutral-900 mb-6">Patient registration</h2>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="form-label">First name</label>
                <input className={`form-input ${errors.first_name ? 'border-danger-500' : ''}`} {...register('first_name')} />
                {errors.first_name && <p className="form-error">{errors.first_name.message}</p>}
              </div>
              <div>
                <label className="form-label">Last name</label>
                <input className={`form-input ${errors.last_name ? 'border-danger-500' : ''}`} {...register('last_name')} />
                {errors.last_name && <p className="form-error">{errors.last_name.message}</p>}
              </div>
            </div>

            <div>
              <label className="form-label">Email address</label>
              <input type="email" className={`form-input ${errors.email ? 'border-danger-500' : ''}`} {...register('email')} />
              {errors.email && <p className="form-error">{errors.email.message}</p>}
            </div>

            <div>
              <label className="form-label">Phone number</label>
              <input type="tel" className={`form-input ${errors.phone ? 'border-danger-500' : ''}`} {...register('phone')} />
              {errors.phone && <p className="form-error">{errors.phone.message}</p>}
            </div>

            <div>
              <label className="form-label">Password</label>
              <input type="password" className={`form-input ${errors.password ? 'border-danger-500' : ''}`} {...register('password')} />
              {errors.password && <p className="form-error">{errors.password.message}</p>}
            </div>

            <div>
              <label className="form-label">Confirm password</label>
              <input type="password" className={`form-input ${errors.confirm_password ? 'border-danger-500' : ''}`} {...register('confirm_password')} />
              {errors.confirm_password && <p className="form-error">{errors.confirm_password.message}</p>}
            </div>

            <button type="submit" className="btn-primary w-full mt-2" disabled={isSubmitting}>
              {isSubmitting ? <><LoadingSpinner size="sm" /> Creating account...</> : 'Create account'}
            </button>
          </form>

          <p className="text-center text-sm text-neutral-500 mt-6">
            Already have an account?{' '}
            <Link to="/login" className="text-primary-600 hover:text-primary-700 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
