import { Link } from 'react-router-dom'
import { FileQuestion } from 'lucide-react'

export default function NotFoundPage() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center px-4">
      <div className="w-14 h-14 bg-neutral-100 rounded-full flex items-center justify-center mb-4">
        <FileQuestion size={28} className="text-neutral-500" />
      </div>
      <h1 className="text-xl font-bold text-neutral-900">Page Not Found</h1>
      <p className="text-sm text-neutral-500 mt-1 max-w-md">
        The page you requested does not exist or has been moved.
      </p>
      <Link to="/dashboard" className="btn-primary btn-sm mt-6">
        Return to Dashboard
      </Link>
    </div>
  )
}
