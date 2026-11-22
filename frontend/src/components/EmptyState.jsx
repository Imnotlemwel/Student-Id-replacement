import { Inbox } from 'lucide-react'

export default function EmptyState({ title = 'Nothing here yet', message = 'Your updates will appear here.' }) {
  return <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center"><Inbox className="mx-auto h-9 w-9 text-slate-400" /><h3 className="mt-3 font-semibold text-slate-800">{title}</h3><p className="mt-1 text-sm text-slate-500">{message}</p></div>
}
