import { useEffect, useState } from 'react'
import api, { errText } from '../api'
import { useAuth } from '../auth'
import { Empty, Loading, Modal, StatusBadge, useToast } from '../ui'

const TABS = [
  { key: '', label: '全部' },
  { key: '0', label: '待接单' },
  { key: '1', label: '已接单' },
  { key: '2', label: '服务中' },
  { key: '3', label: '已完成' },
  { key: '4', label: '已评价' },
  { key: '5', label: '已取消' },
]

export default function Orders() {
  const { user, isAdmin, isWorker, isFamily } = useAuth()
  const [tab, setTab] = useState('')
  const [rows, setRows] = useState(null)
  const [workers, setWorkers] = useState([])
  const [accepting, setAccepting] = useState(null)
  const [rating, setRating] = useState(null)
  const [toast, toastEl] = useToast()

  async function load(status = tab) {
    const { data } = await api.get('/orders', { params: status === '' ? {} : { status_filter: Number(status) } })
    setRows(data)
  }

  useEffect(() => {
    setRows(null)
    load(tab).catch((e) => toast(errText(e), true))
  }, [tab])

  useEffect(() => {
    if (isAdmin) api.get('/workers').then((r) => setWorkers(r.data)).catch(() => {})
  }, [isAdmin])

  async function act(order, action) {
    try {
      await api.post(`/orders/${order.order_id}/${action}`)
      load()
      toast(`操作成功：${order.order_no}`)
    } catch (e) { toast(errText(e), true) }
  }

  const canAccept = (o) => o.status === 0 && (isAdmin || isWorker)
  const canStart = (o) => o.status === 1 && (isAdmin || isWorker)
  const canComplete = (o) => o.status === 2 && (isAdmin || isWorker)
  const canRate = (o) => o.status === 3 && (isAdmin || isFamily)
  const canCancel = (o) => (o.status === 0 || o.status === 1) && (isAdmin || isFamily)

  return (
    <>
      <div className="card">
        <div className="toolbar">
          {TABS.map((t) => (
            <button key={t.key} className={`chip ${tab === t.key ? 'active' : ''}`}
                    style={tab === t.key ? { background: '#2f5c8f', color: '#fff', borderColor: '#2f5c8f' } : {}}
                    onClick={() => setTab(t.key)}>{t.label}</button>
          ))}
          <div className="spacer" />
          <button className="btn btn-ghost btn-sm" onClick={() => load()}>刷新</button>
        </div>

        {!rows ? <Loading /> : rows.length === 0 ? <Empty text="没有符合条件的工单" /> : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>工单号</th><th>老人</th><th>服务项目</th><th>预约时间</th><th>护工</th><th>金额</th><th>状态</th><th>操作</th></tr>
              </thead>
              <tbody>
                {rows.map((o) => (
                  <tr key={o.order_id}>
                    <td style={{ fontSize: 12 }}>{o.order_no}</td>
                    <td>{o.elderly_name}<div style={{ fontSize: 11.5, color: '#6b7688' }}>{o.community_name}</div></td>
                    <td>{o.item_name}</td>
                    <td>{o.appointment_time}</td>
                    <td>{o.worker_name || <span style={{ color: '#9aa4b2' }}>未接单</span>}</td>
                    <td className="num">¥{o.amount.toFixed(2)}</td>
                    <td><StatusBadge status={o.status} name={o.status_name} /></td>
                    <td style={{ whiteSpace: 'nowrap' }}>
                      {canAccept(o) && (
                        <button className="btn btn-sm"
                                onClick={() => (isAdmin ? setAccepting(o) : act(o, 'accept'))}>
                          接单
                        </button>
                      )}
                      {canStart(o) && <button className="btn btn-sm btn-ghost" onClick={() => act(o, 'start')}>开始</button>}
                      {canComplete(o) && <button className="btn btn-sm btn-ghost" onClick={() => act(o, 'complete')}>完成</button>}
                      {canRate(o) && <button className="btn btn-sm btn-ghost" onClick={() => setRating(o)}>评价</button>}
                      {canCancel(o) && (
                        <button className="btn btn-sm btn-danger" style={{ marginLeft: 6 }}
                                onClick={() => act(o, 'cancel')}>取消</button>
                      )}
                      {!canAccept(o) && !canStart(o) && !canComplete(o) && !canRate(o) &&
                        !canCancel(o) && <span style={{ color: '#9aa4b2', fontSize: 12 }}>—</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {accepting && (
        <AcceptModal order={accepting} workers={workers} onClose={() => setAccepting(null)}
                     onDone={() => { setAccepting(null); load(); toast('已派单') }} />
      )}
      {rating && (
        <RateModal order={rating} onClose={() => setRating(null)}
                   onDone={() => { setRating(null); load(); toast('评价已提交') }} />
      )}
      {toastEl}
    </>
  )
}

function AcceptModal({ order, workers, onClose, onDone }) {
  const [workerId, setWorkerId] = useState(workers[0]?.worker_id ?? '')
  const [err, setErr] = useState('')
  async function ok() {
    try {
      await api.post(`/orders/${order.order_id}/accept`, { worker_id: Number(workerId) })
      onDone()
    } catch (e) { setErr(errText(e)) }
  }
  return (
    <Modal title={`派单 · ${order.order_no}`} onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={ok}>确认派单</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="field"><label>选择护工</label>
        <select value={workerId} onChange={(e) => setWorkerId(e.target.value)}>
          {workers.map((w) => (
            <option key={w.worker_id} value={w.worker_id}>
              {w.worker_name} · {w.community_name} · 评分 {w.avg_score}
            </option>
          ))}
        </select>
      </div>
      <p style={{ margin: 0, fontSize: 12.5, color: '#6b7688' }}>
        {order.elderly_name} · {order.item_name} · {order.appointment_time}
      </p>
    </Modal>
  )
}

function RateModal({ order, onClose, onDone }) {
  const [score, setScore] = useState(5)
  const [err, setErr] = useState('')
  async function ok() {
    try {
      await api.post(`/orders/${order.order_id}/rate`, { rating: Number(score) })
      onDone()
    } catch (e) { setErr(errText(e)) }
  }
  return (
    <Modal title={`评价 · ${order.order_no}`} onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={ok}>提交评价</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="field"><label>服务评分</label>
        <select value={score} onChange={(e) => setScore(e.target.value)}>
          {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{"★".repeat(n)}（{n} 分）</option>)}
        </select>
      </div>
      <p style={{ margin: 0, fontSize: 12.5, color: '#6b7688' }}>
        评价后工单状态变为「已评价」，并回写护工平均分。
      </p>
    </Modal>
  )
}
