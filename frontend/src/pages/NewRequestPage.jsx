import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, FileText } from 'lucide-react'
import api from '../services/api.js'
import { getErrorMessage } from '../utils/format.js'
import Alert from '../components/Alert.jsx'

export default function NewRequestPage() {
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [values, setValues] = useState({ loss_type: 'lost', explanation: '' })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  useEffect(() => { api.get('/auth/me/').then(({ data }) => setProfile(data)).catch(e => setError(getErrorMessage(e))) }, [])

  const letter = useMemo(() => {
    if (!profile) return ''
    const fullName = profile.name || profile.username
    const reason = values.loss_type === 'lost' ? 'lost' : 'damaged'
    return [
      'LETTER OF EXPLANATION FOR STUDENT ID REPLACEMENT', '',
      `Date: ${new Intl.DateTimeFormat('en-PH', { dateStyle: 'long' }).format(new Date())}`,
      `To: Department Head, ${profile.department}`,
      'Dalubhasaan ng Lungsod ng Lucena', '',
      'Dear Department Head,', '',
      `I am ${fullName}, Student ID ${profile.student_id}, from ${profile.department}. I am requesting a replacement Student ID because my ID was ${reason}.`, '',
      values.explanation || '[Your explanation will appear here.]', '',
      'I certify that the information above is true and respectfully request your review and approval of my replacement ID request.', '',
      'Respectfully,', '', fullName, `Student ID: ${profile.student_id}`, `Department: ${profile.department}`, '',
      'Department Head review: ______________________________',
      'Signature / approval and date',
    ].join('\n')
  }, [profile, values.loss_type, values.explanation])

  async function submit(event) {
    event.preventDefault(); setError(''); setSaving(true)
    try { const { data } = await api.post('/requests/', values); navigate(`/requests/${data.id}`) }
    catch (reason) { setError(getErrorMessage(reason)) }
    finally { setSaving(false) }
  }

  return <div className="mx-auto max-w-4xl space-y-6"><Link className="inline-flex items-center gap-2 text-sm font-semibold text-blue-800 hover:underline" to="/requests"><ArrowLeft className="h-4 w-4" />Back to my requests</Link><div><p className="text-sm font-semibold text-blue-800">Replacement request</p><h1 className="mt-1 text-3xl font-bold">Write an explanation letter</h1><p className="mt-2 text-slate-600">Gumawa ng letter dito at direktang ipadala ito sa Department Head ng iyong department.</p></div><Alert>{error}</Alert>
    <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm leading-6 text-blue-900">Pagkatapos mong isumite, ang Department Head muna ang magre-review at mag-aapprove. Kapag naaprubahan, saka ito mapupunta sa OSAS. Ipapakita sa letter ang pangalan, Student ID, at department mula sa profile mo.</div>
    {!profile ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500">Loading your profile…</div> : <form onSubmit={submit} className="space-y-5 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200 sm:p-8"><div className="grid gap-5 sm:grid-cols-2"><label className="field-label">Student name<input className="field-input bg-slate-50" value={profile.name || profile.username} readOnly /></label><label className="field-label">Student ID<input className="field-input bg-slate-50" value={profile.student_id || 'Not provided'} readOnly /></label><label className="field-label">Department<input className="field-input bg-slate-50" value={profile.department || 'Not provided'} readOnly /></label><label className="field-label">Replacement reason<select className="field-input" value={values.loss_type} onChange={e => setValues({ ...values, loss_type: e.target.value })}><option value="lost">Lost</option><option value="damaged">Damaged</option></select></label></div>
      <label className="field-label">Your explanation<textarea className="field-input min-h-32 resize-y" required minLength={10} value={values.explanation} onChange={e => setValues({ ...values, explanation: e.target.value })} placeholder="Ipaliwanag kung paano nawala o nasira ang iyong Student ID at kung kailan ito nangyari." /></label>
      <section className="overflow-hidden border border-slate-200"><div className="flex items-center gap-2 border-b border-slate-200 bg-slate-50 px-4 py-3"><FileText className="h-4 w-4 text-blue-800" /><h2 className="text-sm font-semibold text-slate-800">Explanation letter preview</h2></div><pre className="max-h-[28rem] overflow-auto whitespace-pre-wrap break-words p-5 text-sm leading-6 text-slate-700">{letter}</pre></section>
      <div className="flex flex-wrap justify-end gap-3 border-t border-slate-100 pt-5"><Link className="secondary-button" to="/requests">Cancel</Link><button className="primary-button" disabled={saving || !profile.student_id || !profile.department || values.explanation.trim().length < 10}>{saving ? 'Submitting to Department Head…' : 'Submit to Department Head'}</button></div>
    </form>}
  </div>
}
