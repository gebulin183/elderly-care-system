import { Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { useAuth } from './auth'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import { ElderlyDetail, ElderlyList } from './pages/Elderly'
import Orders from './pages/Orders'
import Alerts from './pages/Alerts'
import Admin from './pages/Admin'

const TITLES = {
  '/': '总览看板',
  '/elderly': '老人档案',
  '/orders': '服务工单',
  '/alerts': '健康预警',
  '/admin': '系统管理',
}

function Guard({ children }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  return children
}

function Shell({ children }) {
  const { user, logout, isAdmin } = useAuth()
  const loc = useLocation()
  const title =
    TITLES[loc.pathname] ||
    (loc.pathname.startsWith('/elderly') ? '老人档案 · 详情' : '社区智慧养老服务系统')

  const nav = [
    { to: '/', label: '总览看板', end: true },
    { to: '/elderly', label: '老人档案' },
    { to: '/orders', label: '服务工单' },
    { to: '/alerts', label: '健康预警' },
  ]
  if (isAdmin) nav.push({ to: '/admin', label: '系统管理' })

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <h1>社区智慧养老</h1>
          <p>Elderly Care System v1.0</p>
        </div>
        <nav className="nav">
          {nav.map((n) => (
            <NavLink key={n.to} to={n.to} end={n.end} className={({ isActive }) => (isActive ? 'active' : '')}>
              <i className="dot" />
              {n.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          <div className="who">
            <b>{user?.real_name}</b>
            <br />
            {user?.role_name}
            {user?.community_name ? ` · ${user.community_name}` : ''}
          </div>
          <button className="logout" onClick={logout}>退出登录</button>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <h2>{title}</h2>
          <div className="spacer" />
          <span className="hint">演示数据 · 课程设计</span>
        </header>
        <div className="content">{children}</div>
      </main>
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Guard><Shell><Dashboard /></Shell></Guard>} />
      <Route path="/elderly" element={<Guard><Shell><ElderlyList /></Shell></Guard>} />
      <Route path="/elderly/:id" element={<Guard><Shell><ElderlyDetail /></Shell></Guard>} />
      <Route path="/orders" element={<Guard><Shell><Orders /></Shell></Guard>} />
      <Route path="/alerts" element={<Guard><Shell><Alerts /></Shell></Guard>} />
      <Route path="/admin" element={<Guard><Shell><Admin /></Shell></Guard>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
