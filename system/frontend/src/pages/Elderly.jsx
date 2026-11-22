import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import api, { errText } from '../api'
import { useAuth } from '../auth'
import {
  Badge, Empty, Loading, Modal, StatusBadge, useToast,
} from '../ui'

const CARE = { 1: '自理', 2: '半自理', 3: '不能自理' }

function Vitals({ h }) {
  if (!h) return <span style={{ color: '#9aa4b2' }}>无数据</span>
  const bp = h.systolic ? `${h.systolic}/${h.diastolic}` : '—'
  return (
    <span style={{ fontSize: 12.5 }}>
      <span className={h.is_abnormal ? 'badge badge-red' : ''}>{bp} mmHg</span>
      <span style={{ color: '#6b7688', marginLeft: 8 }}>心率 {h.heart_rate ?? '—'}</span>
      <span style={{ color: '#6b7688', marginLeft: 8 }}>血氧 {h.spo2 ?? '—'}%</span>
    </span>
  )
}

/* --------------------------------- 列表 --------------------------------- */
export function ElderlyList() {
  const { isAdmin } = useAuth()
  const [rows, setRows] = useState(null)
  const [keyword, setKeyword] = useState('')
  const [communities, setCommunities] = useState([])
  const [showNew, setShowNew] = useState(false)
  const [toast, toastEl] = useToast()
  const navigate = useNavigate()

  async function load(kw = '') {
    const { data } = await api.get('/elderly', { params: kw ? { keyword: kw } : {} })
    setRows(data)
  }

  useEffect(() => {
    load().catch((e) => toast(errText(e), true))
    if (isAdmin) api.get('/communities').then((r) => setCommunities(r.data)).catch(() => {})
  }, [])

  return (
    <>
      <div className="card">
        <div className="toolbar">
          <div className="field" style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <input placeholder="按姓名搜索" value={keyword}
                   onChange={(e) => setKeyword(e.target.value)}
                   onKeyDown={(e) => e.key === 'Enter' && load(keyword)} />
          </div>
          <button className="btn btn-ghost btn-sm" onClick={() => load(keyword)}>查询</button>
          <div className="spacer" />
          {isAdmin && <button className="btn btn-sm" onClick={() => setShowNew(true)}>＋ 新建档案</button>}
        </div>

        {!rows ? <Loading /> : rows.length === 0 ? <Empty text="没有可查看的老人档案" /> : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>姓名</th><th>社区</th><th>护理等级</th><th>最近体征</th><th>状态</th><th>操作</th></tr>
              </thead>
              <tbody>
                {rows.map((e) => (
                  <tr key={e.elderly_id}>
                    <td>
                      <Link to={`/elderly/${e.elderly_id}`} style={{ fontWeight: 600 }}>
                        {e.elderly_name}
                      </Link>
                      <span style={{ color: '#6b7688', marginLeft: 8, fontSize: 12 }}>
                        {e.gender === 2 ? '女' : '男'} · {e.age ?? '—'} 岁
                      </span>
                    </td>
                    <td>{e.community_name}</td>
                    <td>{CARE[e.care_level]}</td>
                    <td><Vitals h={e.latest} /></td>
                    <td>{e.status === 1 ? <Badge tone="green">在册</Badge> : <Badge tone="gray">{e.status_name}</Badge>}</td>
                    <td><button className="btn btn-ghost btn-sm"
                                onClick={() => navigate(`/elderly/${e.elderly_id}`)}>详情</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showNew && (
        <NewElderlyModal communities={communities} onClose={() => setShowNew(false)}
                          onSaved={() => { setShowNew(false); load(); toast('档案已创建') }} />
      )}
      {toastEl}
    </>
  )
}

function NewElderlyModal({ communities, onClose, onSaved }) {
  const [form, setForm] = useState({
    elderly_name: '', gender: 1, birth_date: '1950-01-01', id_card: '',
    phone: '', community_id: communities[0]?.community_id ?? 1, address: '',
    care_level: 1, guardian_name: '', guardian_phone: '',
  })
  const [err, setErr] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function save() {
    try {
      await api.post('/elderly', { ...form, gender: Number(form.gender), care_level: Number(form.care_level), community_id: Number(form.community_id) })
      onSaved()
    } catch (e) { setErr(errText(e)) }
  }

  return (
    <Modal title="新建老人档案" onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={save}>保存</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="form-row">
        <div className="field"><label>姓名</label><input value={form.elderly_name} onChange={set('elderly_name')} /></div>
        <div className="field"><label>性别</label>
          <select value={form.gender} onChange={set('gender')}><option value={1}>男</option><option value={2}>女</option></select>
        </div>
      </div>
      <div className="form-row">
        <div className="field"><label>出生日期</label><input type="date" value={form.birth_date} onChange={set('birth_date')} /></div>
        <div className="field"><label>身份证号</label><input value={form.id_card} onChange={set('id_card')} /></div>
      </div>
      <div className="form-row">
        <div className="field"><label>所属社区</label>
          <select value={form.community_id} onChange={set('community_id')}>
            {communities.map((c) => <option key={c.community_id} value={c.community_id}>{c.community_name}</option>)}
          </select>
        </div>
        <div className="field"><label>护理等级</label>
          <select value={form.care_level} onChange={set('care_level')}>
            <option value={1}>自理</option><option value={2}>半自理</option><option value={3}>不能自理</option>
          </select>
        </div>
      </div>
      <div className="field"><label>居住地址</label><input value={form.address} onChange={set('address')} /></div>
      <div className="form-row">
        <div className="field"><label>紧急联系人</label><input value={form.guardian_name} onChange={set('guardian_name')} /></div>
        <div className="field"><label>紧急联系电话</label><input value={form.guardian_phone} onChange={set('guardian_phone')} /></div>
      </div>
    </Modal>
  )
}

/* --------------------------------- 详情 --------------------------------- */
export function ElderlyDetail() {
  const { id } = useParams()
  const { isAdmin, isWorker, isFamily } = useAuth()
  const [detail, setDetail] = useState(null)
  const [health, setHealth] = useState([])
  const [orders, setOrders] = useState([])
  const [items, setItems] = useState([])
  const [showHealth, setShowHealth] = useState(false)
  const [showOrder, setShowOrder] = useState(false)
  const [toast, toastEl] = useToast()

  async function load() {
    const [d, h, o] = await Promise.all([
      api.get(`/elderly/${id}`),
      api.get(`/elderly/${id}/health`, { params: { limit: 30 } }),
      api.get('/orders'),
    ])
    setDetail(d.data)
    setHealth(h.data)
    setOrders(o.data.filter((x) => x.elderly_id === Number(id)))
  }

  useEffect(() => {
    load().catch((e) => toast(errText(e), true))
    api.get('/items').then((r) => setItems(r.data)).catch(() => {})
  }, [id])

  const chart = useMemo(() => {
    if (!health.length) return null
    const w = 560, h = 180, pad = { l: 34, r: 12, t: 12, b: 22 }
    const sys = health.map((x) => x.systolic || 0)
    const dia = health.map((x) => x.diastolic || 0)
    const max = Math.max(160, ...sys, ...dia) + 10
    const min = 50
    const iw = w - pad.l - pad.r
    const ih = h - pad.t - pad.b
    const X = (i) => pad.l + (iw / Math.max(1, health.length - 1)) * i
    const Y = (v) => pad.t + ih - ((v - min) / (max - min)) * ih
    return (
      <svg className="trend" width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
        {[min, (min + max) / 2, max].map((v) => (
          <g key={v}>
            <line x1={pad.l} x2={w - pad.r} y1={Y(v)} y2={Y(v)} stroke="#eef1f6" />
            <text x={pad.l - 6} y={Y(v) + 4} textAnchor="end" className="axis">{Math.round(v)}</text>
          </g>
        ))}
        <polyline points={sys.map((v, i) => `${X(i)},${Y(v)}`).join(' ')}
                  fill="none" stroke="#b4453c" strokeWidth="2.2" />
        <polyline points={dia.map((v, i) => `${X(i)},${Y(v)}`).join(' ')}
                  fill="none" stroke="#2f5c8f" strokeWidth="2.2" />
        {health.map((x, i) => (
          <circle key={x.record_id} cx={X(i)} cy={Y(x.systolic || 0)} r="3"
                  fill="#fff" stroke="#b4453c" strokeWidth="1.8" />
        ))}
        <text x={w - pad.r} y={12} textAnchor="end" className="axis">收缩压（红）/ 舒张压（蓝）</text>
      </svg>
    )
  }, [health])

  if (!detail) return <Loading />

  return (
    <>
      <div style={{ marginBottom: 12 }}>
        <Link to="/elderly" className="btn btn-ghost btn-sm">← 返回列表</Link>
      </div>

      <div className="detail-grid">
        <div>
          <div className="card">
            <div className="card-head"><h3>{detail.elderly_name}</h3>
              <Badge tone={detail.status === 1 ? 'green' : 'gray'}>{detail.status_name}</Badge>
              <div className="spacer" />
              {isFamily && <button className="btn btn-sm" onClick={() => setShowOrder(true)}>预约服务</button>}
              {(isWorker || isAdmin) &&
                <button className="btn btn-sm" onClick={() => setShowHealth(true)}>＋ 记录体征</button>}
            </div>
            <dl className="kv">
              <dt>性别 / 年龄</dt><dd>{detail.gender === 2 ? '女' : '男'} · {detail.age ?? '—'} 岁</dd>
              <dt>身份证号</dt><dd>{detail.id_card}</dd>
              <dt>所属社区</dt><dd>{detail.community_name}</dd>
              <dt>居住地址</dt><dd>{detail.address || '—'}</dd>
              <dt>护理等级</dt><dd>{CARE[detail.care_level]}</dd>
              <dt>紧急联系人</dt><dd>{detail.guardian_name || '—'} {detail.guardian_phone || ''}</dd>
              <dt>家属绑定</dt><dd>{detail.binds.length ? detail.binds.map((b) => b.relation || '家属').join('、') : '未绑定'}</dd>
            </dl>
          </div>

          <div className="card">
            <div className="card-head"><h3>体征趋势</h3>
              <div className="spacer" /><span className="hint">最近 {health.length} 次</span></div>
            {chart || <Empty text="还没有体征记录" />}
          </div>

          <div className="card">
            <div className="card-head"><h3>服务工单</h3></div>
            {orders.length === 0 ? <Empty text="暂无工单" /> : (
              <div className="table-wrap">
                <table>
                  <thead><tr><th>工单号</th><th>项目</th><th>预约时间</th><th>护工</th><th>状态</th><th>评分</th></tr></thead>
                  <tbody>
                    {orders.map((o) => (
                      <tr key={o.order_id}>
                        <td>{o.order_no}</td><td>{o.item_name}</td><td>{o.appointment_time}</td>
                        <td>{o.worker_name || '未接单'}</td>
                        <td><StatusBadge status={o.status} name={o.status_name} /></td>
                        <td>{o.rating ?? '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        <div>
          <div className="card">
            <div className="card-head"><h3>最近体征</h3></div>
            {health.length === 0 ? <Empty /> : (
              <table>
                <thead><tr><th>时间</th><th>血压</th><th>心率</th><th>血氧</th></tr></thead>
                <tbody>
                  {health.slice(-6).reverse().map((x) => (
                    <tr key={x.record_id}>
                      <td style={{ fontSize: 12 }}>{x.measure_time.slice(5)}</td>
                      <td className={x.is_abnormal ? 'num' : 'num'}>{x.systolic ?? '—'}/{x.diastolic ?? '—'}</td>
                      <td className="num">{x.heart_rate ?? '—'}</td>
                      <td className="num">{x.spo2 ?? '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <div className="card">
            <div className="card-head"><h3>体检记录</h3></div>
            {detail.exams.length === 0 ? <Empty text="暂无体检记录" /> : detail.exams.map((x) => (
              <div key={x.exam_id} style={{ padding: '8px 0', borderBottom: '1px dashed #eef1f6' }}>
                <div style={{ fontWeight: 600, fontSize: 13 }}>{x.exam_date} · {x.hospital}</div>
                <div style={{ color: '#6b7688', fontSize: 12.5, marginTop: 3, lineHeight: 1.6 }}>
                  {x.height}cm / {x.weight}kg / BMI {x.bmi}<br />{x.conclusion}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {showHealth && (
        <HealthModal elderlyId={Number(id)} onClose={() => setShowHealth(false)}
                     onSaved={(alerts) => {
                       setShowHealth(false); load()
                       toast(alerts.length ? `已记录，触发 ${alerts.length} 条预警` : '体征已记录', alerts.length > 0)
                     }} />
      )}
      {showOrder && (
        <OrderModal elderlyId={Number(id)} address={detail.address} items={items}
                    onClose={() => setShowOrder(false)}
                    onSaved={() => { setShowOrder(false); load(); toast('预约成功，工单已生成') }} />
      )}
      {toastEl}
    </>
  )
}

function HealthModal({ elderlyId, onClose, onSaved }) {
  const [form, setForm] = useState({ systolic: 135, diastolic: 85, heart_rate: 76, spo2: 97, temperature: 36.5, blood_sugar: 5.6 })
  const [err, setErr] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function save() {
    try {
      const body = { elderly_id: elderlyId }
      for (const [k, v] of Object.entries(form)) body[k] = v === '' ? null : Number(v)
      const { data } = await api.post('/health', body)
      onSaved(data.alerts || [])
    } catch (e) { setErr(errText(e)) }
  }

  return (
    <Modal title="记录体征" onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={save}>保存并判定</button></>}>
      <p style={{ margin: 0, fontSize: 12.5, color: '#6b7688' }}>
        保存后会按阈值自动判定（收缩压 ≥140、血氧 &lt;95、心率 55~100 之外），越界即生成预警。
      </p>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="form-row">
        <div className="field"><label>收缩压 mmHg</label><input type="number" value={form.systolic} onChange={set('systolic')} /></div>
        <div className="field"><label>舒张压 mmHg</label><input type="number" value={form.diastolic} onChange={set('diastolic')} /></div>
      </div>
      <div className="form-row">
        <div className="field"><label>心率 次/分</label><input type="number" value={form.heart_rate} onChange={set('heart_rate')} /></div>
        <div className="field"><label>血氧 %</label><input type="number" value={form.spo2} onChange={set('spo2')} /></div>
      </div>
      <div className="form-row">
        <div className="field"><label>体温 ℃</label><input type="number" step="0.1" value={form.temperature} onChange={set('temperature')} /></div>
        <div className="field"><label>血糖 mmol/L</label><input type="number" step="0.1" value={form.blood_sugar} onChange={set('blood_sugar')} /></div>
      </div>
    </Modal>
  )
}

export function OrderModal({ elderlyId, address, items, onClose, onSaved }) {
  const [itemId, setItemId] = useState(items[0]?.item_id ?? '')
  const [time, setTime] = useState('')
  const [addr, setAddr] = useState(address || '')
  const [err, setErr] = useState('')

  useEffect(() => { if (!itemId && items.length) setItemId(items[0].item_id) }, [items])

  function defaultTime() {
    const d = new Date(Date.now() + 3600 * 1000)
    const pad = (n) => String(n).padStart(2, '0')
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
  }

  async function save() {
    try {
      await api.post('/orders', {
        elderly_id: elderlyId, item_id: Number(itemId),
        appointment_time: time || defaultTime(), service_address: addr,
      })
      onSaved()
    } catch (e) { setErr(errText(e)) }
  }

  const current = items.find((i) => i.item_id === Number(itemId))
  return (
    <Modal title="预约服务" onClose={onClose}
           footer={<><button className="btn btn-ghost" onClick={onClose}>取消</button>
                     <button className="btn" onClick={save}>提交预约</button></>}>
      {err && <div style={{ color: '#b4453c', fontSize: 12.5 }}>{err}</div>}
      <div className="field"><label>服务项目</label>
        <select value={itemId} onChange={(e) => setItemId(e.target.value)}>
          {items.map((i) => <option key={i.item_id} value={i.item_id}>{i.item_name} · ¥{i.price} · {i.duration_min}分钟</option>)}
        </select>
      </div>
      <div className="field"><label>预约时间</label>
        <input type="datetime-local" value={time} placeholder={defaultTime()} onChange={(e) => setTime(e.target.value)} />
      </div>
      <div className="field"><label>上门地址</label><input value={addr} onChange={(e) => setAddr(e.target.value)} /></div>
      {current && <p style={{ fontSize: 12.5, color: '#6b7688', margin: 0 }}>预计金额 ¥{current.price.toFixed(2)}</p>}
    </Modal>
  )
}
