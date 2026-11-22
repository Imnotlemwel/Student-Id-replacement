import { statusLabels } from '../utils/format.js'

const styles = {
  completed: 'bg-emerald-50 text-emerald-700 ring-emerald-200', ready_for_pickup: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  approved: 'bg-blue-50 text-blue-700 ring-blue-200', for_studio_processing: 'bg-indigo-50 text-indigo-700 ring-indigo-200',
  submitted: 'bg-amber-50 text-amber-700 ring-amber-200', department_review: 'bg-amber-50 text-amber-700 ring-amber-200',
  department_signed: 'bg-blue-50 text-blue-800 ring-blue-200', osas_form_requested: 'bg-amber-50 text-amber-700 ring-amber-200',
  student_form: 'bg-indigo-50 text-indigo-700 ring-indigo-200', under_review: 'bg-amber-50 text-amber-700 ring-amber-200',
  needs_correction: 'bg-red-50 text-red-700 ring-red-200', rejected: 'bg-red-50 text-red-700 ring-red-200',
}

export default function StatusBadge({ status }) {
  return <span className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ring-1 ring-inset ${styles[status] || 'bg-slate-100 text-slate-700 ring-slate-200'}`}>{statusLabels[status] || status}</span>
}
