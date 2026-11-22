import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Eye, EyeOff } from 'lucide-react'
import { useAuth } from '../context/AuthContext.jsx'
import { getErrorMessage } from '../utils/format.js'
import Alert from '../components/Alert.jsx'

const initial = { username: '', email: '', first_name: '', last_name: '', student_id: '', department: '', password: '' }
const departments = ['BSIT', 'BSPA', 'BSE', 'BSA', 'BSAIS', 'DHRS', 'BSSW', 'ABELS']

export default function RegisterPage() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [values, setValues] = useState(initial)
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  if (user) return <Navigate to="/dashboard" replace />
  async function submit(event) {
    event.preventDefault(); setError(''); setSaving(true)
    try { await register(values); navigate('/login', { state: { registered: true } }) }
    catch (reason) { setError(getErrorMessage(reason)) }
    finally { setSaving(false) }
  }
  return <main className="grid min-h-screen place-items-center bg-slate-50 px-5 py-10"><section className="w-full max-w-2xl rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200 sm:p-9"><p className="text-sm font-semibold uppercase tracking-widest text-blue-800">Public User registration</p><h1 className="mt-2 text-3xl font-bold">Create your account</h1><p className="mt-2 text-sm text-slate-600">Department Head, OSAS, and Studio accounts are created by the OSAS administrator.</p><form onSubmit={submit} className="mt-7 grid gap-4 sm:grid-cols-2"><div className="sm:col-span-2"><Alert>{error}</Alert></div>{[['first_name','First name'],['last_name','Last name'],['username','Username'],['email','Email address'],['student_id','Student ID']].map(([key,label]) => <label key={key} className="field-label">{label}<input className="field-input" required value={values[key]} onChange={e => setValues({ ...values, [key]: e.target.value })} type={key === 'email' ? 'email' : 'text'} /></label>)}<label className="field-label">Department<select className="field-input" required value={values.department} onChange={e => setValues({ ...values, department: e.target.value })}><option value="" disabled>Select your department</option>{departments.map(department => <option key={department} value={department}>{department}</option>)}</select></label><label className="field-label sm:col-span-2">Password<div className="relative"><input className="field-input pr-12" type={showPassword ? 'text' : 'password'} minLength={8} required value={values.password} onChange={e => setValues({ ...values, password: e.target.value })} /><button type="button" className="absolute inset-y-0 right-0 grid w-11 place-items-center text-slate-500 hover:text-blue-800" onClick={() => setShowPassword(value => !value)} aria-label={showPassword ? 'Hide password' : 'Show password'} aria-pressed={showPassword}>{showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}</button></div><span className="text-xs font-normal text-slate-500">At least 8 characters</span></label><button className="primary-button sm:col-span-2" disabled={saving}>{saving ? 'Creating account…' : 'Create account'}</button></form><p className="mt-5 text-center text-sm text-slate-600">Already registered? <Link className="font-semibold text-blue-800 hover:underline" to="/login">Sign in</Link></p></section></main>
}
