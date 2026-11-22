import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api, { errText } from '../api'
import { useAuth } from '../auth'

const DEMO = [
  { username: 'admin', label: '管理员 · 张建国' },
  { username: 'zhaoming', label: '家属 · 赵明' },
  { username: 'wangli', label: '护工 · 王丽' },
]

export default function Login() {
  const [username, setUsername] = useState('admin')
  const [password, setPassword] = useState('123456')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const { login } = useAuth()
  const navigate = useNavigate()

  async function submit(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post('/auth/login', { username, password })
      login(data.token, data.user)
      navigate('/', { replace: true })
    } catch (err) {
      setError(errText(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-wrap">
      <div className="login-card">
        <div className="login-side">
          <h2>社区智慧养老<br />服务系统</h2>
          <div className="sub">以社区为组织单元，以工单为业务载体，<br />以预警闭环为核心机制的居家养老服务平台。</div>
          <ul>
            <li>老人档案 · 家属绑定</li>
            <li>体征采集 · 阈值预警</li>
            <li>服务工单 · 状态流转</li>
            <li>社区统计 · 服务评价</li>
          </ul>
          <div className="foot">课程设计配套实现 · FastAPI + React + MySQL/SQLite</div>
        </div>

        <form className="login-form" onSubmit={submit}>
          <h3>登录</h3>
          <p className="tip">演示账号密码均为 123456</p>

          <div className="field">
            <label>账号</label>
            <input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" />
          </div>
          <div className="field">
            <label>密码</label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                   autoComplete="current-password" />
          </div>

          {error && <div style={{ color: '#b4453c', fontSize: 12.5, marginBottom: 8 }}>{error}</div>}

          <button className="btn" type="submit" disabled={loading}>
            {loading ? '登录中…' : '登 录'}
          </button>

          <div className="demo">
            <p>快速切换演示身份</p>
            <div className="demo-chips">
              {DEMO.map((d) => (
                <button type="button" key={d.username} className="chip"
                        onClick={() => { setUsername(d.username); setPassword('123456') }}>
                  {d.label}
                </button>
              ))}
            </div>
          </div>
        </form>
      </div>
    </div>
  )
}
