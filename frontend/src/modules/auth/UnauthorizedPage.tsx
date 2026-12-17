import { Link } from 'react-router-dom'
import { ShieldAlert } from 'lucide-react'

export default function UnauthorizedPage() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center px-4">
      <div className="w-14 h-14 bg-danger-50 rounded-full flex items-center justify-center mb-4">
        <ShieldAlert size={28} className="text-danger-600" />
      </div>
      <h1 className="text-xl font-bold text-neutral-900">Access Denied</h1>
      <p className="text-sm text-neutral-500 mt-1 max-w-md">
        You do not have permission to view this page. Contact your administrator if you believe this is an error.
      </p>
      <Link to="/dashboard" className="btn-primary btn-sm mt-6">
        Back to Dashboard
      </Link>
    </div>
  )
}
