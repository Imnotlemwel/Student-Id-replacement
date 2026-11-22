import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { Bell, ClipboardList, FilePlus2, Home, LogOut, Menu, UserRound, X, UserPlus } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import { roleLabels } from '../utils/format.js'

export default function AppLayout() {
  const { user, signOut } = useAuth()
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()
  const links = [
    { to: '/dashboard', label: 'Dashboard', icon: Home },
    { to: '/requests', label: user.role === 'public' ? 'My Requests' : 'Manage Requests', icon: ClipboardList },
    ...(user.role === 'public' ? [{ to: '/requests/new', label: 'New Request', icon: FilePlus2 }] : []),
    ...(user.role === 'osas' ? [{ to: '/users', label: 'Manage Users', icon: UserPlus }] : []),
    { to: '/notifications', label: 'Notifications', icon: Bell },
    { to: '/profile', label: 'Profile', icon: UserRound },
  ]
  function logout() { signOut(); navigate('/login') }

  return <div className="min-h-screen bg-slate-50 lg:flex">
    {open && <button aria-label="Close menu" className="fixed inset-0 z-20 bg-slate-950/40 lg:hidden" onClick={() => setOpen(false)} />}
    <aside className={`fixed inset-y-0 left-0 z-30 flex h-screen w-72 flex-col overflow-hidden bg-[var(--brand-navy)] text-white transition-transform lg:sticky lg:top-0 lg:self-start lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
      <div className="flex items-center justify-between border-b border-white/10 px-5 py-4"><div className="flex min-w-0 items-center gap-3"><img src="/lucena-seal.svg" alt="Dalubhasaan ng Lungsod ng Lucena seal" className="brand-seal h-12 w-12 shrink-0" /><div className="min-w-0"><p className="text-sm font-bold leading-tight">Dalubhasaan ng Lungsod ng Lucena</p><p className="mt-1 text-xs text-blue-200">ID Replacement Portal</p></div></div><button className="lg:hidden" onClick={() => setOpen(false)} aria-label="Close navigation"><X /></button></div>
      <nav className="min-h-0 flex-1 space-y-1 overflow-y-auto px-3 py-5">{links.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 border-l-2 px-4 py-3 text-sm font-medium transition ${isActive ? 'border-[var(--brand-yellow)] bg-white/10 text-white' : 'border-transparent text-blue-100 hover:bg-white/10 hover:text-white'}`}><Icon className="h-5 w-5" />{label}</NavLink>)}</nav>
      <div className="shrink-0 border-t border-white/10 p-4"><div className="mb-3 rounded-xl bg-white/5 px-4 py-3"><p className="truncate text-sm font-semibold">{user.name}</p><p className="mt-1 text-xs text-blue-200">{roleLabels[user.role]}</p></div><button onClick={logout} className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-blue-100 hover:bg-white/10"><LogOut className="h-5 w-5" />Sign out</button></div>
    </aside>
    <div className="min-w-0 flex-1"><header className="sticky top-0 z-10 flex h-16 items-center gap-4 border-b border-slate-200 bg-white/90 px-5 backdrop-blur sm:px-8"><button className="text-slate-600 lg:hidden" aria-label="Open navigation" onClick={() => setOpen(true)}><Menu /></button><div><p className="text-sm font-semibold text-slate-900">Student ID Replacement Portal</p><p className="hidden text-xs text-slate-500 sm:block">Office of Student Affairs and Services</p></div></header><main className="mx-auto max-w-7xl p-5 sm:p-8"><Outlet /></main></div>
  </div>
}
