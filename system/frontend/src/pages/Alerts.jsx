import { useEffect, useState } from 'react'
import api, { errText } from '../api'
import { useAuth } from '../auth'
import { AlertLevelBadge, Badge, Empty, Loading, Modal, useToast } from '../ui'

const FILTERS = [
  { key: '', label: '全部' },
  { key: '0', label: '待处理' },
  { key: '1', label: '处理中' },
  { key: '2', label: '已关闭' },
]

export default function Alerts() {
  const { isAdmin } = useAuth()
  const [filter, setFilter] = useState('0')
  const [rows, setRows] = useState(null)
  const [handling, setHandling] = useState(null)
  const [toast, toastEl] = useToast()

  async function load(key = filter) {
    const { data } = await api.get('/alerts', { params: key === '' ? {} : { status_filter: Number(key) } })
    setRows(data)
  }

  useEffect(() => {
    setRows(null)
    load(filter).catch((e) => toast(errText(e), true))
  }, [filter])

  return (
    <>
      <div className="card">
        <div className="toolbar">
          {FILTERS.map((f) => (
            <button key={f.key} className="chip"
                    style={filter === f.key ? { background: '#2f5c8f', color: '#fff', borderColor: '#2f5c8f' } : {}}
                    onClick={() => setFilter(f.key)}>{f.label}</button>
          ))}
          <div className="spacer" />
          <button className="btn btn-ghost btn-sm" onClick={() => load()}>刷新</button>
        </div>

        {!rows ? <Loading /> : rows.length === 0 ? <Empty text="没有符合条件的预警" /> : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>老人</th><th>类型</th><th>级别</th><th>预警内容</th><th>预警时间</th><th>状态</th><th>处置结果</th><th>操作</th></tr>
              </thead>
              <tbody>
                {rows.map((a) => (
                  <tr key={a.alert_id}>
                    <td>{a.elderly_name}</td>
                    <td>{a.alert_type_name}</td>
                    <td><AlertLevelBadge level={a.alert_level} /></td>
                    <td style={{ maxWidth: 280 }}>{a.content}</td>
                    <td style={{ whiteSpace: 'nowrap' }}>{a.alert_time}</td>
                    <td>
                      <Badge tone={a.status === 2 ? 'green' : a.status === 1 ? 'orange' : 'red'}>
                        {a.status_name}
                      </Badge>
                    </td>
                    <td style={{ fontSize: 12.5, color: '#6b7688' }}>
                      {a.handle_remark || '—'}
                      {a.handle_time && <div style={{ fontSize: 11.5 }}>{a.handle_time}</div>}
                    </td>
                    <td>
                      {isAdmin && a.status !== 2
                        ? <button className="btn btn-sm" onClick={() => setHandling(a)}>处置</button>
                        : <span style={{ color: '#9aa4b2', fontSize: 12 }}>—</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {handling && (
        <HandleModal alert={handling} onClose={() => setHandling(null)}
                     onDone={() => { setHandling(null); load(); toast('预警已处置') }} />
      )}
      {toastEl}
    </>
  )
}

function HandleModal({ alert, onClose, onDone }) {
  const [status, setStatus] = useState(2)
  const [remark, setRemark] = useState('已电话联系家属并安排随访')
  const [err, setErr] = useState('')

  async function ok() {
    try {
      await api.post(`/alerts/${alert.alert_id}/handle`, { status: Number(status), handle_remark: remark })
      onDone()
    } catch (e) { setErr(errText(e)) }
  }

  return (
    <Modal title={`处置预警 · ${alert.elderly_name}`} onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={ok}>提交处置</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="field"><label>预警内容</label>
        <div style={{ fontSize: 13, color: '#6b7688' }}>{alert.content}（{alert.alert_time}）</div>
      </div>
      <div className="field"><label>处置状态</label>
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value={1}>处理中</option>
          <option value={2}>已关闭</option>
        </select>
      </div>
      <div className="field"><label>处置结果</label>
        <textarea rows={3} value={remark} onChange={(e) => setRemark(e.target.value)} />
      </div>
    </Modal>
  )
}
