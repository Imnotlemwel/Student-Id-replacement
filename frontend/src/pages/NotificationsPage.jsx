import { useCallback, useEffect, useState } from 'react'
import { Bell, Check } from 'lucide-react'
import { Link } from 'react-router-dom'
import api from '../services/api.js'
import { formatDate, getErrorMessage } from '../utils/format.js'
import Alert from '../components/Alert.jsx'
import EmptyState from '../components/EmptyState.jsx'

export default function NotificationsPage() {
  const [items, setItems] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const refresh = useCallback(() => api.get('/notifications/').then(({ data }) => setItems(data)).catch(e => setError(getErrorMessage(e))).finally(() => setLoading(false)), [])
  useEffect(() => { refresh() }, [refresh])
  async function markRead(id) {
    try { await api.post(`/notifications/${id}/read/`); setItems(current => current.map(item => item.id === id ? { ...item, is_read: true } : item)) }
    catch (e) { setError(getErrorMessage(e)) }
  }
  return <div className="mx-auto max-w-4xl space-y-6"><div><p className="text-sm font-semibold text-blue-800">Updates</p><h1 className="mt-1 text-3xl font-bold">Notifications</h1><p className="mt-2 text-slate-600">Status changes and updates for your requests.</p></div><Alert>{error}</Alert>{loading ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading notifications…</div> : items.length === 0 ? <EmptyState title="You’re all caught up" message="New request updates will appear here." /> : <div className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200"><div className="divide-y divide-slate-100">{items.map(note => <article key={note.id} className={`flex items-start gap-4 p-5 ${note.is_read ? '' : 'bg-blue-50/50'}`}><span className="rounded-xl bg-blue-100 p-2 text-blue-800"><Bell className="h-5 w-5" /></span><div className="min-w-0 flex-1"><p className="font-medium text-slate-900">{note.message}</p><p className="mt-1 text-xs text-slate-500">{formatDate(note.created_at)}</p><Link className="mt-2 inline-block text-sm font-semibold text-blue-800 hover:underline" to={`/requests/${note.request}`}>View request</Link></div>{!note.is_read && <button onClick={() => markRead(note.id)} title="Mark as read" className="rounded-lg p-2 text-slate-500 hover:bg-white hover:text-emerald-700"><Check className="h-4 w-4" /></button>}</article>)}</div></div>}</div>
}
