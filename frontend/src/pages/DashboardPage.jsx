import { useEffect, useState } from 'react'
import { ArrowRight, CheckCircle2, Clock3, FilePlus2, Files, IdCard, Search } from 'lucide-react'
import { Link } from 'react-router-dom'
import api from '../services/api.js'
import { useAuth } from '../context/AuthContext.jsx'
import { getErrorMessage, roleLabels } from '../utils/format.js'
import StatusBadge from '../components/StatusBadge.jsx'
import Alert from '../components/Alert.jsx'
import EmptyState from '../components/EmptyState.jsx'

export default function DashboardPage() {
  const { user } = useAuth()
  const [items, setItems] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  useEffect(() => { api.get('/requests/').then(({ data }) => setItems(data)).catch(e => setError(getErrorMessage(e))).finally(() => setLoading(false)) }, [])
  const counts = {
    total: items.length,
    pending: items.filter(x => ['submitted', 'department_review', 'department_signed', 'osas_form_requested', 'student_form', 'under_review', 'needs_correction'].includes(x.status)).length,
    ready: items.filter(x => x.status === 'ready_for_pickup').length,
    completed: items.filter(x => x.status === 'completed').length,
  }
  const staff = user.role !== 'public'
  const cards = [
    { label: staff ? 'All requests' : 'My requests', value: counts.total, icon: Files, color: 'bg-blue-50 text-blue-800' },
    { label: 'Awaiting action', value: counts.pending, icon: Clock3, color: 'bg-amber-50 text-amber-700' },
    { label: 'Ready for pickup', value: counts.ready, icon: IdCard, color: 'bg-indigo-50 text-indigo-700' },
    { label: 'Completed', value: counts.completed, icon: CheckCircle2, color: 'bg-emerald-50 text-emerald-700' },
  ]
  return <div className="space-y-7"><div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold text-blue-800">{roleLabels[user.role]}</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Good day, {user.name}</h1><p className="mt-2 text-slate-600">Here’s the latest overview of ID replacement requests.</p></div>{user.role === 'public' && <Link className="primary-button" to="/requests/new"><FilePlus2 className="h-4 w-4" />New replacement request</Link>}</div><Alert>{error}</Alert>
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{cards.map(({ label, value, icon: Icon, color }) => <section key={label} className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200"><div className="flex items-center justify-between"><p className="text-sm font-medium text-slate-600">{label}</p><span className={`rounded-xl p-2 ${color}`}><Icon className="h-5 w-5" /></span></div><p className="mt-4 text-3xl font-bold text-slate-900">{loading ? '—' : value}</p></section>)}</div>
    <section><div className="mb-4 flex items-center justify-between"><div><h2 className="text-lg font-bold text-slate-900">Recent requests</h2><p className="text-sm text-slate-500">Latest updates from the portal</p></div><Link className="inline-flex items-center gap-2 text-sm font-semibold text-blue-800 hover:underline" to="/requests">View all <ArrowRight className="h-4 w-4" /></Link></div>
      {loading ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading requests…</div> : items.length === 0 ? <EmptyState title="No requests yet" message={staff ? 'New student requests will show here.' : 'Start a request when you need a replacement ID.'} /> : <div className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200"><div className="divide-y divide-slate-100">{items.slice(0,5).map(item => <Link key={item.id} to={`/requests/${item.id}`} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4 hover:bg-slate-50"><div><p className="font-semibold text-slate-900">{item.control_number || `Request #${item.id}`}</p><p className="mt-1 text-sm text-slate-500">{staff ? item.student_name : item.loss_type} - {new Date(item.created_at).toLocaleDateString('en-PH')}</p></div><div className="flex items-center gap-3">{!staff && item.status === 'approved' ? <span className="max-w-64 bg-emerald-50 px-3 py-1 text-center text-xs font-semibold leading-5 text-emerald-800 ring-1 ring-emerald-200">Please go to Life Studio to have your photo taken</span> : <StatusBadge status={item.status} />}<ArrowRight className="h-4 w-4 text-slate-400" /></div></Link>)}</div></div>}
    </section>
    {items.length > 0 && <div className="rounded-2xl bg-blue-950 p-6 text-white sm:flex sm:items-center sm:justify-between"><div><p className="text-sm text-blue-200">Need help?</p><p className="mt-1 font-semibold">Check the status and review notes on any request.</p></div><Link to="/requests" className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-white hover:underline sm:mt-0"><Search className="h-4 w-4" />Open requests</Link></div>}
  </div>
}
