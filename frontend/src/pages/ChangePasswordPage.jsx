import { useState } from 'react'
import { Eye, EyeOff } from 'lucide-react'
import { Navigate, useNavigate } from 'react-router-dom'
import api from '../services/api.js'
import { useAuth } from '../context/AuthContext.jsx'
import { getErrorMessage } from '../utils/format.js'
import Alert from '../components/Alert.jsx'

export default function ChangePasswordPage() {
  const { user, updateUserProfile, signOut } = useAuth()
  const navigate = useNavigate()
  const [values, setValues] = useState({ current_password: '', new_password: '', confirm_password: '' })
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  if (!user) return <Navigate to="/login" replace />
  async function submit(event) {
    event.preventDefault(); setError('')
    if (values.new_password !== values.confirm_password) { setError('New passwords do not match.'); return }
    setSaving(true)
    try {
      const { data } = await api.post('/auth/change-password/', { current_password: values.current_password, new_password: values.new_password })
      updateUserProfile(data)
      navigate('/dashboard', { replace: true })
    } catch (reason) { setError(getErrorMessage(reason)) }
    finally { setSaving(false) }
  }
  return <main className="grid min-h-screen place-items-center bg-slate-50 p-5"><section className="w-full max-w-md bg-white p-7 shadow-sm ring-1 ring-slate-200"><p className="text-sm font-semibold uppercase tracking-widest text-blue-800">Account security</p><h1 className="mt-2 text-2xl font-bold">Change your password</h1><p className="mt-2 text-sm text-slate-600">Set a private password with at least 12 characters to continue.</p><form onSubmit={submit} className="mt-6 space-y-4"><Alert>{error}</Alert><label className="field-label">Current password<input className="field-input" type={show ? 'text' : 'password'} autoComplete="current-password" required value={values.current_password} onChange={e => setValues({ ...values, current_password: e.target.value })} /></label><label className="field-label">New password<div className="relative"><input className="field-input pr-12" type={show ? 'text' : 'password'} autoComplete="new-password" minLength={12} required value={values.new_password} onChange={e => setValues({ ...values, new_password: e.target.value })} /><button type="button" className="absolute inset-y-0 right-0 grid w-11 place-items-center text-slate-500" onClick={() => setShow(!show)} aria-label={show ? 'Hide passwords' : 'Show passwords'}>{show ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}</button></div></label><label className="field-label">Confirm new password<input className="field-input" type={show ? 'text' : 'password'} autoComplete="new-password" required value={values.confirm_password} onChange={e => setValues({ ...values, confirm_password: e.target.value })} /></label><button className="primary-button w-full" disabled={saving}>{saving ? 'Saving…' : 'Update password'}</button></form><button onClick={signOut} className="mt-4 w-full text-sm text-slate-600 underline">Sign out</button></section></main>
}
