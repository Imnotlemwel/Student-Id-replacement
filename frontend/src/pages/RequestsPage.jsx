import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight, Search } from 'lucide-react'
import api from '../services/api.js'
import { useAuth } from '../context/AuthContext.jsx'
import { formatDate, getErrorMessage, statusLabels } from '../utils/format.js'
import StatusBadge from '../components/StatusBadge.jsx'
import Alert from '../components/Alert.jsx'
import EmptyState from '../components/EmptyState.jsx'

export default function RequestsPage() {
  const { user } = useAuth()
  const [items, setItems] = useState([])
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('all')
  const [loading, setLoading] = useState(true)
  useEffect(() => { api.get('/requests/').then(({ data }) => setItems(data)).catch(e => setError(getErrorMessage(e))).finally(() => setLoading(false)) }, [])
  const filtered = useMemo(() => items.filter(item => (status === 'all' || item.status === status) && (`${item.control_number || ''} ${item.student_name || ''} ${item.student_username || ''} ${item.id}`.toLowerCase().includes(search.toLowerCase()))), [items, search, status])
  return <div className="space-y-6"><div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold text-blue-800">Request management</p><h1 className="mt-1 text-3xl font-bold">{user.role === 'public' ? 'My Requests' : 'All Requests'}</h1><p className="mt-2 text-slate-600">Search requests and follow their current status.</p></div>{user.role === 'public' && <Link to="/requests/new" className="primary-button">New request</Link>}</div><Alert>{error}</Alert>
    <div className="flex flex-col gap-3 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200 sm:flex-row"><label className="relative flex-1"><Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" /><input className="field-input pl-10" placeholder="Search by control number or student" value={search} onChange={e => setSearch(e.target.value)} /></label><select className="field-input sm:w-56" value={status} onChange={e => setStatus(e.target.value)}><option value="all">All statuses</option>{Object.entries(statusLabels).map(([key,label]) => <option key={key} value={key}>{label}</option>)}</select></div>
    {loading ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading requests…</div> : filtered.length === 0 ? <EmptyState title="No matching requests" message="Try another search or status filter." /> : <div className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
      <div className="divide-y divide-slate-100 md:hidden">{filtered.map(item => <Link key={item.id} to={`/requests/${item.id}`} className="block space-y-3 p-4 hover:bg-slate-50"><div className="flex items-start justify-between gap-3"><div className="min-w-0"><p className="break-words font-semibold text-slate-900">{item.control_number || `Request #${item.id}`}</p>{user.role !== 'public' && <p className="mt-1 truncate text-sm text-slate-600">{item.student_name || item.student_username}</p>}</div><StatusBadge status={item.status} /></div><div className="flex flex-wrap justify-between gap-x-4 gap-y-1 text-xs text-slate-500"><span className="capitalize">{item.loss_type}</span><span>{formatDate(item.created_at)}</span></div></Link>)}</div>
      <div className="hidden overflow-x-auto md:block"><table className="min-w-full text-left text-sm"><thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-5 py-4">Request</th>{user.role !== 'public' && <th className="px-5 py-4">Student</th>}<th className="px-5 py-4">Reason</th><th className="px-5 py-4">Submitted</th><th className="px-5 py-4">Status</th><th className="px-5 py-4"></th></tr></thead><tbody className="divide-y divide-slate-100">{filtered.map(item => <tr key={item.id} className="hover:bg-slate-50"><td className="px-5 py-4 font-semibold text-slate-900">{item.control_number || `Request #${item.id}`}</td>{user.role !== 'public' && <td className="px-5 py-4"><p className="font-medium text-slate-800">{item.student_name || item.student_username}</p><p className="text-xs text-slate-500">@{item.student_username}</p></td>}<td className="px-5 py-4 text-slate-600">{item.loss_type}</td><td className="px-5 py-4 text-slate-600">{formatDate(item.created_at)}</td><td className="px-5 py-4"><StatusBadge status={item.status} /></td><td className="px-5 py-4"><ArrowUpRight className="h-4 w-4 text-blue-800" /></td></tr>)}</tbody></table></div>
    </div>}
  </div>
}
