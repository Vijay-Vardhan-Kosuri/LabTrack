import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { FlaskConical, CheckCircle } from 'lucide-react'
import { authApi } from '../../api/auth'
import LoadingSpinner from '../../components/ui/LoadingSpinner'

const schema = z.object({ email: z.string().email('Enter a valid email address.') })
type FormData = z.infer<typeof schema>

export default function ForgotPasswordPage() {
  const [submitted, setSubmitted] = useState(false)
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    await authApi.requestPasswordReset(data.email)
    setSubmitted(true)
  }

  if (submitted) {
    return (
      <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4">
        <div className="w-full max-w-md card p-8 text-center">
          <CheckCircle size={48} className="text-lab-500 mx-auto mb-4" />
          <h2 className="text-lg font-semibold text-neutral-900 mb-2">Check your email</h2>
          <p className="text-sm text-neutral-600 mb-6">
            If an account with that email address exists, a password reset link has been sent.
            The link expires in 2 hours.
          </p>
          <Link to="/login" className="btn-primary">Back to sign in</Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-primary-600 rounded-xl mb-4">
            <FlaskConical size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-neutral-900">Reset your password</h1>
          <p className="text-sm text-neutral-500 mt-1">We will send a reset link to your email.</p>
        </div>

        <div className="card p-8">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
            <div>
              <label className="form-label" htmlFor="email">Email address</label>
              <input
                id="email"
                type="email"
                className={`form-input ${errors.email ? 'border-danger-500' : ''}`}
                {...register('email')}
              />
              {errors.email && <p className="form-error">{errors.email.message}</p>}
            </div>

            <button type="submit" className="btn-primary w-full" disabled={isSubmitting}>
              {isSubmitting ? <><LoadingSpinner size="sm" /> Sending...</> : 'Send reset link'}
            </button>
          </form>

          <p className="text-center text-sm text-neutral-500 mt-6">
            <Link to="/login" className="text-primary-600 hover:text-primary-700">Back to sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
