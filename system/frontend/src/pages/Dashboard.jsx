import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api, { errText } from '../api'
import { AlertLevelBadge, Donut, Empty, Loading, StatCard, TrendChart } from '../ui'

const STATUS_COLORS = {
  待接单: '#8b95a5',
  已接单: '#4b86c4',
  服务中: '#e0a23c',
  已完成: '#2f7d4f',
  已评价: '#6a4b9b',
  已取消: '#b4453c',
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/stats/overview')
      .then((r) => setData(r.data))
      .catch((e) => setError(errText(e)))
  }, [])

  if (error) return <div className="card">{error}</div>
  if (!data) return <Loading />

  const cards = data.cards
  const statusData = data.order_status.map((s) => ({
    name: s.name, count: s.count, color: STATUS_COLORS[s.name] || '#8b95a5',
  }))

  return (
    <>
      <div className="grid-cards">
        <StatCard label="在册老人" value={cards.elderly_count} unit="人" hint="状态为在册" />
        <StatCard label="服务工单" value={cards.order_count} unit="单" hint="含全部状态"
                  tone="purple" />
        <StatCard label="待处置预警" value={cards.open_alerts} unit="条" hint="未关闭的预警"
                  tone={cards.open_alerts > 0 ? 'red' : 'green'} />
        <StatCard label="在岗护工" value={cards.worker_count} unit="人"
                  hint={`已完成金额 ¥${cards.amount.toFixed(0)}`} tone="green" />
      </div>

      <div className="detail-grid">
        <div>
          <div className="card">
            <div className="card-head">
              <h3>社区服务概览</h3>
              <div className="spacer" />
              <span className="hint">按社区维度统计</span>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>社区</th><th>在册老人</th><th>工单数</th><th>已完成金额</th><th>预警数</th></tr>
                </thead>
                <tbody>
                  {data.communities.map((c) => (
                    <tr key={c.community_id}>
                      <td>{c.community_name}</td>
                      <td className="num">{c.elderly_count}</td>
                      <td className="num">{c.order_count}</td>
                      <td className="num">¥{c.amount.toFixed(2)}</td>
                      <td className="num">{c.alert_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <div className="card-head">
              <h3>近 7 天异常体征</h3>
              <div className="spacer" />
              <span className="hint">单位：次</span>
            </div>
            <TrendChart data={data.abnormal_trend} />
          </div>
        </div>

        <div>
          <div className="card">
            <div className="card-head"><h3>工单状态分布</h3></div>
            {statusData.length ? <Donut data={statusData} /> : <Empty />}
          </div>

          <div className="card">
            <div className="card-head">
              <h3>待处置预警</h3>
              <div className="spacer" />
              <Link to="/alerts" className="btn btn-ghost btn-sm">查看全部</Link>
            </div>
            {data.recent_alerts.length === 0 && <Empty text="没有待处置预警" />}
            {data.recent_alerts.map((a) => (
              <div className="alert-row" key={a.alert_id}>
                <div>
                  <div className="who">{a.elderly_name}</div>
                  <div className="what">{a.content}</div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 4 }}>
                  <AlertLevelBadge level={a.level} />
                  <span className="when">{a.time}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </>
  )
}
