import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie } from 'recharts'
import { Database, Music, Car, Gauge, RefreshCw, CheckCircle2, Loader2 } from 'lucide-react'
import { apiInitDb, apiInitStatus, type Stats } from '../api/client'

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444',
  '#06b6d4', '#84cc16', '#f97316', '#ec4899', '#6366f1']

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [initialized, setInitialized] = useState(false)
  const [loading, setLoading] = useState(true)
  const [initializing, setInitializing] = useState(false)
  const [initMsg, setInitMsg] = useState('')

  const loadStats = async () => {
    setLoading(true)
    try {
      const status = await apiInitStatus()
      setInitialized(status.initialized)
      setStats(status)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadStats() }, [])

  const handleInit = async () => {
    setInitializing(true)
    setInitMsg('')
    try {
      const res = await apiInitDb()
      setInitMsg(res.message)
      // Poll until DB ready
      let tries = 0
      const poll = setInterval(async () => {
        const status = await apiInitStatus()
        if (status.total_files > 0 || tries++ > 30) {
          clearInterval(poll)
          setInitialized(true)
          setStats(status)
          setInitializing(false)
        }
      }, 2000)
    } catch (e: any) {
      setInitMsg(e?.response?.data?.detail || 'Error initializing database')
      setInitializing(false)
    }
  }

  const statCards = stats
    ? [
        { label: 'Tổng số file', value: stats.total_files, icon: Music, color: 'text-blue-400' },
        { label: 'Hãng xe', value: stats.total_brands, icon: Car, color: 'text-purple-400' },
        { label: 'Model xe', value: stats.total_models, icon: Car, color: 'text-emerald-400' },
        { label: 'Mức RPM', value: stats.rpm_distribution.length, icon: Gauge, color: 'text-amber-400' },
      ]
    : []

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Tổng quan hệ CSDL tiếng động cơ</p>
        </div>
        <button
          onClick={loadStats}
          disabled={loading}
          className="flex items-center gap-2 px-3 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg text-sm text-gray-300 transition-colors"
        >
          <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Init banner */}
      {!initialized && !loading && (
        <div className="bg-amber-950/40 border border-amber-800/50 rounded-xl p-5 flex items-start gap-4">
          <Database className="text-amber-400 flex-shrink-0 mt-0.5" size={20} />
          <div className="flex-1">
            <p className="text-amber-200 font-medium">Database chưa được khởi tạo</p>
            <p className="text-amber-400/70 text-sm mt-1">
              Nhấn nút bên dưới để trích xuất đặc trưng từ toàn bộ {' '}
              file âm thanh và lưu vào SQLite database.
            </p>
            <div className="mt-3 flex items-center gap-3">
              <button
                onClick={handleInit}
                disabled={initializing}
                className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-400 disabled:opacity-60 text-black font-medium rounded-lg text-sm transition-colors"
              >
                {initializing ? <Loader2 size={14} className="animate-spin" /> : <Database size={14} />}
                {initializing ? 'Đang khởi tạo...' : 'Khởi tạo Database'}
              </button>
              {initMsg && <p className="text-amber-400 text-sm">{initMsg}</p>}
            </div>
          </div>
        </div>
      )}

      {initialized && (
        <div className="bg-emerald-950/40 border border-emerald-800/50 rounded-xl p-3 flex items-center gap-3">
          <CheckCircle2 className="text-emerald-400" size={18} />
          <p className="text-emerald-300 text-sm">Database đã sẵn sàng</p>
        </div>
      )}

      {/* Stat cards */}
      {loading ? (
        <div className="flex items-center justify-center h-32">
          <Loader2 className="animate-spin text-blue-400" size={28} />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            {statCards.map(({ label, value, icon: Icon, color }) => (
              <div key={label} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                <div className="flex items-center justify-between mb-3">
                  <p className="text-gray-500 text-xs uppercase tracking-wider">{label}</p>
                  <Icon size={18} className={color} />
                </div>
                <p className="text-3xl font-bold text-white">{value}</p>
              </div>
            ))}
          </div>

          {stats && stats.total_files > 0 && (
            <div className="grid grid-cols-2 gap-4">
              {/* RPM Distribution */}
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                <h2 className="text-sm font-semibold text-gray-300 mb-4">Phân phối theo RPM</h2>
                <ResponsiveContainer width="100%" height={200}>
                  <BarChart data={stats.rpm_distribution} barSize={48}>
                    <XAxis
                      dataKey="rpm"
                      tick={{ fill: '#9ca3af', fontSize: 12 }}
                      tickFormatter={(v) => `${v} RPM`}
                    />
                    <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
                    <Tooltip
                      contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
                      labelStyle={{ color: '#f3f4f6' }}
                      cursor={{ fill: 'rgba(255,255,255,0.05)' }}
                    />
                    <Bar dataKey="count" name="Số file" radius={[4, 4, 0, 0]}>
                      {stats.rpm_distribution.map((_, i) => (
                        <Cell key={i} fill={COLORS[i % COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              {/* Brand Distribution */}
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                <h2 className="text-sm font-semibold text-gray-300 mb-4">Phân phối theo hãng xe</h2>
                <ResponsiveContainer width="100%" height={200}>
                  <PieChart>
                    <Pie
                      data={stats.brand_distribution}
                      dataKey="count"
                      nameKey="brand"
                      cx="50%"
                      cy="50%"
                      outerRadius={75}
                      label={({ name, percent }) =>
                        (percent ?? 0) > 0.05 ? `${name} ${((percent ?? 0) * 100).toFixed(0)}%` : ''
                      }
                      labelLine={false}
                    >
                      {stats.brand_distribution.map((_, i) => (
                        <Cell key={i} fill={COLORS[i % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
