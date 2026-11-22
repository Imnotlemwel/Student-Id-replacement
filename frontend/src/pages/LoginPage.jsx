import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { Eye, EyeOff } from 'lucide-react'
import { useAuth } from '../context/AuthContext.jsx'
import { getErrorMessage } from '../utils/format.js'
import Alert from '../components/Alert.jsx'

export default function LoginPage() {
  const { user, signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [values, setValues] = useState({ username: '', password: '' })
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  if (user) return <Navigate to={user.must_change_password ? '/change-password' : '/dashboard'} replace />
  async function submit(event) {
    event.preventDefault(); setError(''); setSaving(true)
    try { const signedInUser = await signIn(values.username, values.password); navigate(signedInUser.must_change_password ? '/change-password' : '/dashboard') }
    catch (reason) { setError(getErrorMessage(reason)) }
    finally { setSaving(false) }
  }
  return <div className="grid min-h-screen bg-slate-50 lg:grid-cols-2">
    <section className="hidden flex-col justify-between bg-[var(--brand-navy)] p-12 text-white lg:flex"><div className="flex items-center gap-4"><img src="/lucena-seal.svg" alt="Dalubhasaan ng Lungsod ng Lucena seal" className="brand-seal h-16 w-16" /><div><p className="font-bold">Dalubhasaan ng Lungsod ng Lucena</p><p className="text-sm text-blue-200">Student ID Replacement Portal</p></div></div><div className="max-w-lg"><p className="text-sm font-semibold uppercase tracking-[0.2em] text-blue-200">Office of Student Affairs and Services</p><h1 className="mt-5 text-4xl font-bold leading-tight">A simpler way to replace your student ID.</h1><p className="mt-5 text-blue-100">Submit your request, follow each review step, and get notified when your ID is ready.</p></div><p className="border-l-4 border-[var(--brand-yellow)] pl-3 text-sm text-blue-200">Secure student services portal</p></section>
    <section className="grid place-items-center px-5 py-12"><div className="w-full max-w-md"><div className="mb-8 flex items-center gap-3 lg:hidden"><img src="/lucena-seal.svg" alt="Dalubhasaan ng Lungsod ng Lucena seal" className="brand-seal h-12 w-12" /><div className="font-bold text-slate-900">Student ID Portal</div></div><p className="text-sm font-semibold uppercase tracking-widest text-blue-800">Welcome back</p><h2 className="mt-2 text-3xl font-bold text-slate-900">Sign in to your account</h2><p className="mt-2 text-slate-600">Use your portal username and password.</p>{location.state?.registered && <div className="mt-5"><Alert tone="success">Account created. Sign in to continue.</Alert></div>}<form onSubmit={submit} className="mt-8 space-y-5"><Alert>{error}</Alert><label className="field-label">Username<input className="field-input" autoComplete="username" required value={values.username} onChange={e => setValues({ ...values, username: e.target.value })} /></label><label className="field-label">Password<div className="relative"><input className="field-input pr-12" type={showPassword ? 'text' : 'password'} autoComplete="current-password" required value={values.password} onChange={e => setValues({ ...values, password: e.target.value })} /><button type="button" className="absolute inset-y-0 right-0 grid w-11 place-items-center text-slate-500 hover:text-blue-800" onClick={() => setShowPassword(value => !value)} aria-label={showPassword ? 'Hide password' : 'Show password'} aria-pressed={showPassword}>{showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}</button></div></label><button className="primary-button w-full" disabled={saving}>{saving ? 'Signing in…' : 'Sign in'}</button></form><p className="mt-6 text-center text-sm text-slate-600">New to the portal? <Link className="font-semibold text-blue-800 hover:underline" to="/register">Create a public account</Link></p></div></section>
  </div>
}
