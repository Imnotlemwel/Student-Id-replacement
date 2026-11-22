import { useCallback, useEffect, useState } from 'react'
import { UserPlus, Users, RefreshCw } from 'lucide-react'
import api from '../services/api.js'
import { getErrorMessage, roleLabels } from '../utils/format.js'
import Alert from '../components/Alert.jsx'
import EmptyState from '../components/EmptyState.jsx'

const departments = ['BSIT', 'BSPA', 'BSE', 'BSA', 'BSAIS', 'DHRS', 'BSSW', 'ABELS']
const initial = { username: '', email: '', first_name: '', last_name: '', role: 'department_head', department: '', password: '' }

export default function UsersPage() {
  const [users, setUsers] = useState([])
  const [values, setValues] = useState(initial)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const refresh = useCallback(() => api.get('/auth/staff-users/').then(({ data }) => setUsers(data)).catch(e => setError(getErrorMessage(e))).finally(() => setLoading(false)), [])
  useEffect(() => { refresh() }, [refresh])

  async function submit(event) {
    event.preventDefault(); setError(''); setSuccess(''); setSaving(true)
    try {
      await api.post('/auth/staff-users/', values)
      setSuccess(`Account for ${values.username} created.`)
      setValues(initial)
      await refresh()
    } catch (e) { setError(getErrorMessage(e)) }
    finally { setSaving(false) }
  }

  return <div className="space-y-4"><div><p className="text-sm font-semibold text-blue-800">OSAS administration</p><h1 className="mt-1 text-3xl font-bold">Manage Users</h1><p className="mt-2 text-slate-600">Gumawa ng Department Head at Studio accounts para makagamit sila ng portal.</p></div>
    <div className="grid min-w-0 items-start gap-5 lg:grid-cols-[minmax(17rem,0.9fr)_minmax(0,1.1fr)]"><form onSubmit={submit} className="min-w-0 space-y-3 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200"><div className="mb-1 flex items-center gap-3"><span className="rounded-xl bg-blue-50 p-2 text-blue-800"><UserPlus className="h-5 w-5" /></span><div><h2 className="font-bold">Add a staff account</h2><p className="text-sm text-slate-500">Set initial sign-in details.</p></div></div><Alert>{error}</Alert>{success && <Alert tone="success">{success}</Alert>}
      <div className="grid gap-3 sm:grid-cols-2"><label className="field-label">Username<input className="field-input" required autoComplete="off" value={values.username} onChange={e => setValues({ ...values, username: e.target.value })} /></label><label className="field-label">Account role<select className="field-input" value={values.role} onChange={e => setValues({ ...values, role: e.target.value, department: '' })}><option value="department_head">Department Head</option><option value="studio">ID Studio</option><option value="osas">OSAS Admin</option></select></label></div>
      {values.role === 'department_head' && <label className="field-label">Department<select className="field-input" required value={values.department} onChange={e => setValues({ ...values, department: e.target.value })}><option value="" disabled>Select a department</option>{departments.map(department => <option key={department} value={department}>{department}</option>)}</select></label>}
      <label className="field-label">Initial password<input className="field-input" type="password" minLength={8} autoComplete="new-password" required value={values.password} onChange={e => setValues({ ...values, password: e.target.value })} /><span className="text-xs font-normal text-slate-500">At least 8 characters. Common passwords are rejected.</span></label>
      <details className="text-sm"><summary className="cursor-pointer font-medium text-blue-800">Optional profile details</summary><div className="mt-3 grid gap-3 sm:grid-cols-2"><label className="field-label">First name<input className="field-input" value={values.first_name} onChange={e => setValues({ ...values, first_name: e.target.value })} /></label><label className="field-label">Last name<input className="field-input" value={values.last_name} onChange={e => setValues({ ...values, last_name: e.target.value })} /></label><label className="field-label sm:col-span-2">Email address<input className="field-input" type="email" value={values.email} onChange={e => setValues({ ...values, email: e.target.value })} /></label></div></details>
      <button disabled={saving} className="primary-button w-full"><UserPlus className="h-4 w-4" />{saving ? 'Creating account…' : 'Create account'}</button>
      <p className="text-xs text-slate-500">Ibigay nang ligtas sa account holder ang username at initial password.</p>
    </form>
    <section className="min-w-0 space-y-3"><div className="flex items-center justify-between"><div><h2 className="text-lg font-bold">Portal staff</h2><p className="text-sm text-slate-500">Department Head, Studio, and OSAS accounts</p></div><span className="rounded-xl bg-white p-2.5 text-slate-600 shadow-sm ring-1 ring-slate-200"><Users className="h-5 w-5" /></span></div>
      {loading ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading users…</div> : users.length === 0 ? <EmptyState title="No staff accounts yet" message="Use the form to create a Department Head or Studio account." /> : <div className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200"><div className="divide-y divide-slate-100">{users.map(person => <article key={person.id} className="flex items-center justify-between gap-3 p-4"><div className="min-w-0"><p className="truncate font-semibold text-slate-900">{person.first_name || person.last_name ? `${person.first_name} ${person.last_name}`.trim() : person.username}</p><p className="mt-1 truncate text-sm text-slate-500">@{person.username}{person.email ? ` · ${person.email}` : ''}</p></div><div className="shrink-0 text-right"><span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-800">{roleLabels[person.role]}</span>{person.department && <p className="mt-1 text-xs text-slate-500">{person.department}</p>}</div></article>)}</div></div>}
    </section></div>
  </div>
}
