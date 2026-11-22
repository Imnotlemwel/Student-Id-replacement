import { CircleAlert } from 'lucide-react'

export default function Alert({ children, tone = 'error' }) {
  if (!children) return null
  const colors = tone === 'success' ? 'bg-emerald-50 text-emerald-800 ring-emerald-200' : 'bg-red-50 text-red-800 ring-red-200'
  return <div role="alert" className={`flex gap-2 rounded-xl p-3 text-sm ring-1 ${colors}`}><CircleAlert className="mt-0.5 h-4 w-4 shrink-0" />{children}</div>
}
