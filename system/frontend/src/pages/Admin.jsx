import { useEffect, useState } from 'react'
import api, { errText } from '../api'
import { Badge, Empty, Loading, Modal, useToast } from '../ui'

export default function Admin() {
  const [users, setUsers] = useState(null)
  const [items, setItems] = useState(null)
  const [communities, setCommunities] = useState(null)
  const [showItem, setShowItem] = useState(false)
  const [toast, toastEl] = useToast()

  async function load() {
    const [u, i, c] = await Promise.all([
      api.get('/users'), api.get('/items'), api.get('/communities'),
    ])
    setUsers(u.data); setItems(i.data); setCommunities(c.data)
  }

  useEffect(() => { load().catch((e) => toast(errText(e), true)) }, [])

  return (
    <>
      <div className="card">
        <div className="card-head"><h3>系统用户</h3><div className="spacer" />
          <span className="hint">密码统一为 123456（BCrypt 存储）</span></div>
        {!users ? <Loading /> : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>账号</th><th>姓名</th><th>角色</th><th>社区</th><th>手机号</th><th>状态</th><th>最近登录</th></tr></thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.user_id}>
                    <td>{u.username}</td><td>{u.real_name}</td>
                    <td><Badge tone={u.role === 3 ? 'purple' : u.role === 2 ? 'blue' : 'green'}>{u.role_name}</Badge></td>
                    <td>{u.community_name || '—'}</td><td>{u.phone}</td>
                    <td>{u.status === 1 ? '正常' : '停用'}</td>
                    <td style={{ fontSize: 12 }}>{u.last_login_time || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="detail-grid">
        <div className="card">
          <div className="card-head"><h3>服务项目</h3><div className="spacer" />
            <button className="btn btn-sm" onClick={() => setShowItem(true)}>＋ 新增项目</button></div>
          {!items ? <Loading /> : items.length === 0 ? <Empty /> : (
            <table>
              <thead><tr><th>项目</th><th>价格</th><th>时长</th><th>说明</th></tr></thead>
              <tbody>
                {items.map((i) => (
                  <tr key={i.item_id}>
                    <td>{i.item_name}</td>
                    <td className="num">¥{i.price.toFixed(2)}</td>
                    <td className="num">{i.duration_min} 分钟</td>
                    <td style={{ color: '#6b7688', fontSize: 12.5 }}>{i.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        <div className="card">
          <div className="card-head"><h3>社区网格</h3></div>
          {!communities ? <Loading /> : (
            <table>
              <thead><tr><th>社区</th><th>网格</th><th>管理员</th><th>电话</th></tr></thead>
              <tbody>
                {communities.map((c) => (
                  <tr key={c.community_id}>
                    <td>{c.community_name}</td><td>{c.grid_no}</td>
                    <td>{c.manager_name}</td><td>{c.manager_phone}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {showItem && (
        <NewItemModal onClose={() => setShowItem(false)}
                      onSaved={() => { setShowItem(false); load(); toast('服务项目已新增') }} />
      )}
      {toastEl}
    </>
  )
}

function NewItemModal({ onClose, onSaved }) {
  const [form, setForm] = useState({ item_name: '', price: 60, duration_min: 60, description: '' })
  const [err, setErr] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function ok() {
    try {
      await api.post('/items', {
        item_name: form.item_name.trim(),
        price: Number(form.price),
        duration_min: Number(form.duration_min),
        description: form.description,
      })
      onSaved()
    } catch (e) { setErr(errText(e)) }
  }

  return (
    <Modal title="新增服务项目" onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={ok}>保存</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="field"><label>项目名称</label><input value={form.item_name} onChange={set('item_name')} /></div>
      <div className="form-row">
        <div className="field"><label>价格（元）</label><input type="number" value={form.price} onChange={set('price')} /></div>
        <div className="field"><label>时长（分钟）</label><input type="number" value={form.duration_min} onChange={set('duration_min')} /></div>
      </div>
      <div className="field"><label>项目说明</label><textarea rows={2} value={form.description} onChange={set('description')} /></div>
    </Modal>
  )
}
