import { useState } from 'react'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { useAuth } from '../../context/AuthContext'
import { authApi } from '../../api/auth'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'

interface ProfileForm {
  first_name: string
  last_name: string
  phone: string
}

interface PasswordForm {
  current_password: string
  new_password: string
  confirm_password: string
}

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [changingPwd, setChangingPwd] = useState(false)

  const profileForm = useForm<ProfileForm>({
    defaultValues: {
      first_name: user?.first_name || '',
      last_name: user?.last_name || '',
      phone: user?.phone || '',
    },
  })

  const pwdForm = useForm<PasswordForm>()

  const onProfileSubmit = async (data: ProfileForm) => {
    try {
      await authApi.updateProfile(data)
      await refreshUser()
      toast.success('Profile updated.')
    } catch {
      toast.error('Failed to update profile.')
    }
  }

  const onPasswordSubmit = async (data: PasswordForm) => {
    if (data.new_password !== data.confirm_password) {
      toast.error('New passwords do not match.')
      return
    }
    setChangingPwd(true)
    try {
      await authApi.changePassword({
        current_password: data.current_password,
        new_password: data.new_password,
        confirm_new_password: data.confirm_password,
      })
      toast.success('Password changed successfully.')
      pwdForm.reset()
    } catch {
      toast.error('Could not change password. Verify your current password.')
    } finally {
      setChangingPwd(false)
    }
  }

  return (
    <div className="max-w-3xl space-y-6">
      <PageHeader
        title="My Profile"
        subtitle="Manage your personal information and security settings."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Profile' }]}
      />

      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-semibold text-neutral-900">Account Details</h3>
            <p className="text-xs text-neutral-500">{user?.email}</p>
          </div>
          <div className="flex gap-1.5">
            {(user?.roles || []).map((r) => (
              <StatusBadge key={r} status="active" label={r.replace('_', ' ')} />
            ))}
          </div>
        </div>

        <form onSubmit={profileForm.handleSubmit(onProfileSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="form-label">First name</label>
              <input className="form-input" {...profileForm.register('first_name', { required: true })} />
            </div>
            <div>
              <label className="form-label">Last name</label>
              <input className="form-input" {...profileForm.register('last_name', { required: true })} />
            </div>
          </div>
          <div>
            <label className="form-label">Phone</label>
            <input className="form-input" {...profileForm.register('phone')} />
          </div>
          <button type="submit" className="btn-primary btn-sm" disabled={profileForm.formState.isSubmitting}>
            Save Changes
          </button>
        </form>
      </div>

      <div className="card p-6">
        <h3 className="text-sm font-semibold text-neutral-900 mb-4">Change Password</h3>
        <form onSubmit={pwdForm.handleSubmit(onPasswordSubmit)} className="space-y-4 max-w-md">
          <div>
            <label className="form-label">Current password</label>
            <input type="password" className="form-input" {...pwdForm.register('current_password', { required: true })} />
          </div>
          <div>
            <label className="form-label">New password</label>
            <input type="password" className="form-input" {...pwdForm.register('new_password', { required: true, minLength: 10 })} />
          </div>
          <div>
            <label className="form-label">Confirm new password</label>
            <input type="password" className="form-input" {...pwdForm.register('confirm_password', { required: true })} />
          </div>
          <button type="submit" className="btn-secondary btn-sm" disabled={changingPwd}>
            {changingPwd ? 'Updating...' : 'Update Password'}
          </button>
        </form>
      </div>
    </div>
  )
}
