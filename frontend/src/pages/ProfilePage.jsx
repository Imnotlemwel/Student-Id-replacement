import { useEffect, useState } from 'react'
import { Building2, IdCard, Mail, Pencil, Save, UserRound, X } from 'lucide-react'
import api from '../services/api.js'
import { useAuth } from '../context/AuthContext.jsx'
import { getErrorMessage, roleLabels } from '../utils/format.js'
import Alert from '../components/Alert.jsx'

const departments = ['BSIT', 'BSPA', 'BSE', 'BSA', 'BSAIS', 'DHRS', 'BSSW', 'ABELS']

export default function ProfilePage() {
  const { user, updateUserProfile } = useAuth()
  const [profile, setProfile] = useState(null)
  const [original, setOriginal] = useState(null)
  const [editing, setEditing] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [saving, setSaving] = useState(false)
  useEffect(() => { api.get('/auth/me/').then(({ data }) => { setProfile(data); setOriginal(data) }).catch(e => setError(getErrorMessage(e))) }, [])

  function update(key, value) { setProfile(current => ({ ...current, [key]: value })) }
  async function save(event) {
    event.preventDefault(); setError(''); setSuccess(''); setSaving(true)
    try {
      const { data } = await api.patch('/auth/me/', {
        first_name: profile.first_name,
        last_name: profile.last_name,
        email: profile.email,
        ...(profile.role === 'public' ? { student_id: profile.student_id, department: profile.department } : {}),
      })
      setProfile(data)
      setOriginal(data)
      setEditing(false)
      updateUserProfile(data)
      setSuccess('Na-update ang profile mo.')
    } catch (e) { setError(getErrorMessage(e)) }
    finally { setSaving(false) }
  }

  function cancelEdit() {
    setProfile(original)
    setEditing(false)
    setError('')
  }

  return <div className="mx-auto max-w-4xl space-y-6"><div><p className="text-sm font-semibold text-blue-800">Account</p><h1 className="mt-1 text-3xl font-bold">Profile</h1><p className="mt-2 text-slate-600">I-update ang impormasyon ng account mo rito.</p></div><Alert>{error}</Alert>{success && <Alert tone="success">{success}</Alert>}
    {!profile ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading profile…</div> : <form onSubmit={save} className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200"><div className="bg-[var(--brand-navy)] px-6 py-6 text-white"><div className="grid h-12 w-12 place-items-center bg-white/10"><UserRound className="h-6 w-6" /></div><h2 className="mt-3 text-xl font-bold">{profile.name || user.name}</h2><p className="mt-1 text-sm text-blue-200">{roleLabels[profile.role]}</p></div>
      <div className="grid gap-5 p-6 sm:grid-cols-2"><label className="field-label">First name<input className={`field-input ${!editing ? 'bg-slate-50' : ''}`} readOnly={!editing} value={profile.first_name || ''} onChange={e => update('first_name', e.target.value)} /></label><label className="field-label">Last name<input className={`field-input ${!editing ? 'bg-slate-50' : ''}`} readOnly={!editing} value={profile.last_name || ''} onChange={e => update('last_name', e.target.value)} /></label><label className="field-label"><span className="flex items-center gap-2"><UserRound className="h-4 w-4" />Username</span><input className="field-input bg-slate-50" value={profile.username} readOnly /></label><label className="field-label"><span className="flex items-center gap-2"><Mail className="h-4 w-4" />Email</span><input className={`field-input ${!editing ? 'bg-slate-50' : ''}`} type="email" readOnly={!editing} value={profile.email || ''} onChange={e => update('email', e.target.value)} /></label>
        {profile.role === 'public' ? <><label className="field-label"><span className="flex items-center gap-2"><IdCard className="h-4 w-4" />Student ID</span><input className={`field-input ${!editing ? 'bg-slate-50' : ''}`} readOnly={!editing} value={profile.student_id || ''} onChange={e => update('student_id', e.target.value)} /></label><label className="field-label"><span className="flex items-center gap-2"><Building2 className="h-4 w-4" />Department</span><select className={`field-input ${!editing ? 'bg-slate-50' : ''}`} disabled={!editing} required value={profile.department || ''} onChange={e => update('department', e.target.value)}><option value="" disabled>Select a department</option>{departments.map(department => <option key={department} value={department}>{department}</option>)}</select></label></> : <><label className="field-label"><span className="flex items-center gap-2"><IdCard className="h-4 w-4" />Account role</span><input className="field-input bg-slate-50" value={roleLabels[profile.role]} readOnly /></label><label className="field-label"><span className="flex items-center gap-2"><Building2 className="h-4 w-4" />Department</span><input className="field-input bg-slate-50" value={profile.department || '—'} readOnly /><span className="text-xs font-normal text-slate-500">Role and department are managed by OSAS.</span></label></>}
      </div><div className="flex justify-end gap-3 border-t border-slate-100 px-6 py-4">{editing ? <><button type="button" className="secondary-button" onClick={cancelEdit}><X className="h-4 w-4" />Cancel</button><button type="submit" className="primary-button" disabled={saving}><Save className="h-4 w-4" />{saving ? 'Saving…' : 'Save changes'}</button></> : <button type="button" className="primary-button" onClick={() => { setSuccess(''); setEditing(true) }}><Pencil className="h-4 w-4" />Edit</button>}</div>
    </form>}
  </div>
}
