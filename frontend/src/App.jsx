import { Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext.jsx'
import AppLayout from './layouts/AppLayout.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import RequestsPage from './pages/RequestsPage.jsx'
import NewRequestPage from './pages/NewRequestPage.jsx'
import RequestDetailsPage from './pages/RequestDetailsPage.jsx'
import NotificationsPage from './pages/NotificationsPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import UsersPage from './pages/UsersPage.jsx'
import ChangePasswordPage from './pages/ChangePasswordPage.jsx'

function Protected({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="grid min-h-screen place-items-center text-slate-500">Loading portal…</div>
  if (user?.must_change_password) return <Navigate to="/change-password" replace />
  return user ? children : <Navigate to="/login" replace />
}

function RoleHome() {
  const { user } = useAuth()
  return <Navigate to={user ? '/dashboard' : '/login'} replace />
}

export default function App() {
  return <AuthProvider><Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route path="/change-password" element={<ChangePasswordPage />} />
    <Route path="/" element={<RoleHome />} />
    <Route path="/" element={<Protected><AppLayout /></Protected>}>
      <Route path="dashboard" element={<DashboardPage />} />
      <Route path="requests" element={<RequestsPage />} />
      <Route path="requests/new" element={<NewRequestPage />} />
      <Route path="requests/:id" element={<RequestDetailsPage />} />
      <Route path="notifications" element={<NotificationsPage />} />
      <Route path="profile" element={<ProfilePage />} />
      <Route path="users" element={<UsersPage />} />
    </Route>
    <Route path="*" element={<RoleHome />} />
  </Routes></AuthProvider>
}
