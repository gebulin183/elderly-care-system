/* ---------- 通用小组件 ---------- */
import { useEffect, useState } from 'react'

export function useToast() {
  const [state, setState] = useState(null)
  useEffect(() => {
    if (!state) return undefined
    const timer = setTimeout(() => setState(null), 2600)
    return () => clearTimeout(timer)
  }, [state])
  const show = (msg, err = false) => setState({ msg, err })
  const el = state ? <div className={`toast ${state.err ? 'err' : ''}`}>{state.msg}</div> : null
  return [show, el]
}

export function Badge({ tone = 'gray', children }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

export function AlertLevelBadge({ level }) {
  const map = { 1: ['blue', '提醒'], 2: ['orange', '一般'], 3: ['red', '紧急'] }
  const [tone, text] = map[level] || ['gray', '—']
  return <Badge tone={tone}>{text}</Badge>
}

export function StatusBadge({ status, name }) {
  const map = { 0: 'gray', 1: 'blue', 2: 'orange', 3: 'green', 4: 'purple', 5: 'red' }
  return <Badge tone={map[status] || 'gray'}>{name}</Badge>
}

export function StatCard({ label, value, unit, hint, tone = 'blue' }) {
  return (
    <div className={`stat-card tone-${tone}`}>
      <div className="stat-label">{label}</div>
      <div className="stat-value">
        {value}
        {unit && <span className="stat-unit">{unit}</span>}
      </div>
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  )
}

export function Modal({ title, onClose, children, footer }) {
  return (
    <div className="modal-mask" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal">
        <div className="modal-head">
          <h3>{title}</h3>
          <button className="icon-btn" onClick={onClose} aria-label="关闭">×</button>
        </div>
        <div className="modal-body">{children}</div>
        {footer && <div className="modal-foot">{footer}</div>}
      </div>
    </div>
  )
}

/* 环形图：按 count 占比画弧 */
export function Donut({ data, size = 150 }) {
  const total = data.reduce((s, d) => s + d.count, 0)
  const r = size / 2 - 14
  const c = 2 * Math.PI * r
  let acc = 0
  return (
    <div className="donut-wrap">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#eef1f6" strokeWidth="18" />
        {total > 0 &&
          data.map((d, i) => {
            const len = (d.count / total) * c
            const el = (
              <circle
                key={i}
                cx={size / 2}
                cy={size / 2}
                r={r}
                fill="none"
                stroke={d.color}
                strokeWidth="18"
                strokeDasharray={`${len} ${c - len}`}
                strokeDashoffset={-acc}
                transform={`rotate(-90 ${size / 2} ${size / 2})`}
                strokeLinecap="butt"
              />
            )
            acc += len
            return el
          })}
        <text x="50%" y="46%" textAnchor="middle" className="donut-total">{total}</text>
        <text x="50%" y="60%" textAnchor="middle" className="donut-sub">合计</text>
      </svg>
      <ul className="donut-legend">
        {data.map((d) => (
          <li key={d.name}>
            <i style={{ background: d.color }} />
            <span>{d.name}</span>
            <b>{d.count}</b>
          </li>
        ))}
      </ul>
    </div>
  )
}

/* 折线图：近 7 天异常体征次数 */
export function TrendChart({ data, width = 520, height = 170 }) {
  if (!data?.length) return <div className="empty">暂无数据</div>
  const pad = { l: 28, r: 12, t: 12, b: 24 }
  const max = Math.max(1, ...data.map((d) => d.count))
  const iw = width - pad.l - pad.r
  const ih = height - pad.t - pad.b
  const x = (i) => pad.l + (iw / Math.max(1, data.length - 1)) * i
  const y = (v) => pad.t + ih - (v / max) * ih
  const points = data.map((d, i) => `${x(i)},${y(d.count)}`).join(' ')
  return (
    <svg className="trend" width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      {[0, 0.5, 1].map((t) => (
        <g key={t}>
          <line x1={pad.l} x2={width - pad.r} y1={y(max * t)} y2={y(max * t)} stroke="#eef1f6" />
          <text x={pad.l - 8} y={y(max * t) + 4} textAnchor="end" className="axis">{Math.round(max * t)}</text>
        </g>
      ))}
      <polyline points={points} fill="none" stroke="#2f5c8f" strokeWidth="2.4" strokeLinejoin="round" />
      {data.map((d, i) => (
        <circle key={d.date} cx={x(i)} cy={y(d.count)} r="3.6" fill="#fff" stroke="#2f5c8f" strokeWidth="2" />
      ))}
      {data.map((d, i) => (
        <text key={`t${d.date}`} x={x(i)} y={height - 6} textAnchor="middle" className="axis">
          {d.date.slice(5)}
        </text>
      ))}
    </svg>
  )
}

export function Empty({ text = '暂无数据' }) {
  return <div className="empty">{text}</div>
}

export function Loading() {
  return <div className="empty">加载中…</div>
}
