import { useEffect, useMemo, useState } from 'react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  ResponsiveContainer, Tooltip, Legend,
  ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, ZAxis,
} from 'recharts'
import { Loader2, BarChart2, X, Info } from 'lucide-react'
import { apiListFiles, type AudioFile } from '../api/client'

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444',
  '#06b6d4', '#84cc16', '#f97316', '#ec4899', '#6366f1']

// Mô tả đầy đủ của 4 trục trên biểu đồ
const FEATURE_FULL: Record<string, { label: string; desc: string; high: string; low: string }> = {
  ZCR: {
    label: 'ZCR — Tần suất đổi dấu (Zero-Crossing Rate)',
    desc: 'Đếm số lần tín hiệu âm thanh đổi từ dương sang âm (hoặc ngược lại) trong một giây. Giá trị càng cao, âm thanh càng phức tạp và nhiều dao động nhỏ.',
    high: 'Cao → động cơ chạy ở vòng tua lớn, có tiếng rít, rung nhiều, âm thanh "gai"',
    low:  'Thấp → động cơ chạy êm, nhịp nhàng, ít nhiễu và dao động phụ',
  },
  RMSE: {
    label: 'RMSE — Năng lượng âm trung bình (Root Mean Square Energy)',
    desc: 'Đo mức độ mạnh yếu tổng thể của âm thanh trong từng đoạn thời gian. Tương tự như "âm lượng trung bình" nhưng tính theo năng lượng vật lý.',
    high: 'Cao → động cơ hoạt động mạnh, tải lớn, tăng tốc mạnh hoặc RPM cao',
    low:  'Thấp → động cơ chạy không tải hoặc tốc độ thấp, tiếng nhỏ và nhẹ',
  },
  Centroid: {
    label: 'Centroid — Trọng tâm phổ tần số (Spectral Centroid)',
    desc: 'Xác định tần số trung tâm nơi phần lớn năng lượng âm thanh tập trung. Giống như "trọng tâm" của phổ — cho biết âm thanh nghiêng về tần số cao hay thấp.',
    high: 'Cao → âm thanh sáng, nhiều thành phần tần số cao, nghe sắc và chói',
    low:  'Thấp → âm thanh trầm, năng lượng chủ yếu ở bass, nghe trầm và nặng',
  },
  Bandwidth: {
    label: 'Bandwidth — Độ rộng dải tần (Spectral Bandwidth)',
    desc: 'Đo mức độ lan rộng của năng lượng âm thanh trên toàn bộ dải tần số. Phản ánh sự đa dạng hay đơn điệu trong thành phần âm của động cơ.',
    high: 'Cao → âm thanh phức tạp, nhiều tần số cùng xuất hiện (động cơ cũ hoặc có sự cố)',
    low:  'Thấp → âm thanh thuần, ít thành phần tần số, hoạt động ổn định và đều đặn',
  },
}

// Tính độ phân tán (std dev đơn giản) của một tập giá trị
function spreadLevel(values: number[]): 'thấp' | 'trung bình' | 'cao' {
  if (values.length < 2) return 'thấp'
  const mean = values.reduce((a, b) => a + b, 0) / values.length
  const std = Math.sqrt(values.map(v => (v - mean) ** 2).reduce((a, b) => a + b, 0) / values.length)
  if (std < 0.08) return 'thấp'
  if (std < 0.2)  return 'trung bình'
  return 'cao'
}

function RadarInsight({ selected }: { selected: AudioFile[] }) {
  const keys = ['zcr_norm', 'rmse_norm', 'centroid_norm', 'bandwidth_norm'] as const
  const labels = ['ZCR', 'RMSE', 'Centroid', 'Bandwidth']

  const analysis = useMemo(() => {
    if (selected.length < 2) return []
    return keys.map((k, i) => {
      const vals = selected.map(f => f[k] as number)
      const spread = spreadLevel(vals)
      const maxFile = selected[vals.indexOf(Math.max(...vals))]
      const minFile = selected[vals.indexOf(Math.min(...vals))]
      return { label: labels[i], spread, maxFile, minFile, max: Math.max(...vals), min: Math.min(...vals) }
    })
  }, [selected])

  if (!analysis.length) return null

  const dominated = analysis.filter(a => a.spread === 'thấp')
  const varied = analysis.filter(a => a.spread === 'cao')

  return (
    <div className="mt-4 space-y-3">
      <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Nhận xét tự động</p>

      {/* Tổng quan */}
      <div className="bg-gray-800/60 rounded-lg p-3 text-xs text-gray-400 leading-relaxed">
        {varied.length === 0 && (
          <p>
            <span className="text-emerald-400 font-medium">Các file được chọn khá tương đồng nhau</span> trên cả 4 đặc trưng —
            hình radar có hình dạng gần giống nhau, nghĩa là các động cơ này hoạt động ở chế độ tương tự.
          </p>
        )}
        {varied.length > 0 && dominated.length === 0 && (
          <p>
            <span className="text-amber-400 font-medium">Các file có sự khác biệt rõ rệt</span> ở hầu hết đặc trưng.
            Hình radar trải rộng và không đồng đều — đây là các động cơ có tính chất âm thanh khác nhau đáng kể.
          </p>
        )}
        {varied.length > 0 && dominated.length > 0 && (
          <p>
            Các file <span className="text-blue-400 font-medium">tương đồng</span> ở {dominated.map(d => d.label).join(', ')}, nhưng
            <span className="text-amber-400 font-medium"> khác biệt rõ</span> ở {varied.map(d => d.label).join(', ')}.
          </p>
        )}
      </div>

      {/* Chi tiết từng trục */}
      <div className="grid grid-cols-2 gap-2">
        {analysis.map(a => (
          <div key={a.label} className="bg-gray-800/40 rounded-lg p-3 text-xs space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-gray-300 font-medium">{a.label}</span>
              <span className={`px-1.5 py-0.5 rounded text-xs font-medium ${
                a.spread === 'thấp' ? 'bg-emerald-900/50 text-emerald-400' :
                a.spread === 'trung bình' ? 'bg-blue-900/50 text-blue-400' :
                'bg-amber-900/50 text-amber-400'
              }`}>
                Phân tán {a.spread}
              </span>
            </div>
            <p className="text-gray-500">
              Cao nhất: <span className="text-gray-300">{a.maxFile.brand} {a.maxFile.model} ({(a.max * 100).toFixed(0)}%)</span>
            </p>
            <p className="text-gray-500">
              Thấp nhất: <span className="text-gray-300">{a.minFile.brand} {a.minFile.model} ({(a.min * 100).toFixed(0)}%)</span>
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}

function ScatterInsight({
  selected, xKey, yKey, xLabel, yLabel, interpretation,
}: {
  selected: AudioFile[]
  xKey: keyof AudioFile
  yKey: keyof AudioFile
  xLabel: string
  yLabel: string
  interpretation: { clustered: string; spread: string; xHigh: string; yHigh: string }
}) {
  const analysis = useMemo(() => {
    if (selected.length < 2) return null
    const xs = selected.map(f => f[xKey] as number)
    const ys = selected.map(f => f[yKey] as number)
    const xSpread = spreadLevel(xs)
    const ySpread = spreadLevel(ys)
    const overall = (xSpread === 'thấp' && ySpread === 'thấp') ? 'clustered'
      : (xSpread === 'cao' || ySpread === 'cao') ? 'spread' : 'medium'
    const maxX = selected[xs.indexOf(Math.max(...xs))]
    const maxY = selected[ys.indexOf(Math.max(...ys))]
    return { xSpread, ySpread, overall, maxX, maxY }
  }, [selected, xKey, yKey])

  if (!analysis) return null

  return (
    <div className="mt-3 bg-gray-800/40 rounded-lg p-3 text-xs text-gray-400 space-y-2 leading-relaxed">
      <p className="font-semibold text-gray-400 uppercase tracking-wider text-xs">Nhận xét</p>
      <p>
        {analysis.overall === 'clustered'
          ? <><span className="text-emerald-400 font-medium">Các điểm tập trung gần nhau</span> → {interpretation.clustered}</>
          : <><span className="text-amber-400 font-medium">Các điểm phân tán</span> → {interpretation.spread}</>
        }
      </p>
      <div className="grid grid-cols-2 gap-2 pt-1">
        <p><span className="text-blue-400">{xLabel} cao nhất:</span> {analysis.maxX.brand} {analysis.maxX.model} — {interpretation.xHigh}</p>
        <p><span className="text-purple-400">{yLabel} cao nhất:</span> {analysis.maxY.brand} {analysis.maxY.model} — {interpretation.yHigh}</p>
      </div>
    </div>
  )
}

export default function Visualize() {
  const [allFiles, setAllFiles] = useState<AudioFile[]>([])
  const [selected, setSelected] = useState<AudioFile[]>([])
  const [loading, setLoading] = useState(true)
  const [brand, setBrand] = useState('')
  const [model, setModel] = useState('')
  const [showGuide, setShowGuide] = useState(false)

  useEffect(() => {
    apiListFiles()
      .then(setAllFiles)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const brands = [...new Set(allFiles.map(f => f.brand))].sort()
  const models = brand
    ? [...new Set(allFiles.filter(f => f.brand === brand).map(f => f.model))].sort()
    : []
  const filtered = allFiles.filter(f =>
    (!brand || f.brand === brand) && (!model || f.model === model)
  )

  const toggleSelect = (f: AudioFile) => {
    if (selected.find(s => s.id === f.id)) {
      setSelected(prev => prev.filter(s => s.id !== f.id))
    } else if (selected.length < 10) {
      setSelected(prev => [...prev, f])
    }
  }

  // Radar data — dùng tên đầy đủ thay vì viết tắt
  const radarData = [
    { feature: 'ZCR',       key: 'zcr_norm' },
    { feature: 'RMSE',      key: 'rmse_norm' },
    { feature: 'Centroid',  key: 'centroid_norm' },
    { feature: 'Bandwidth', key: 'bandwidth_norm' },
  ].map(({ feature, key }) => {
    const obj: Record<string, number | string> = { feature }
    selected.forEach(f => {
      obj[`${f.brand} ${f.model} ${f.rpm}`] = parseFloat(((f[key as keyof AudioFile] as number) * 100).toFixed(1))
    })
    return obj
  })

  const scatter1 = selected.map(f => ({
    x: parseFloat(f.zcr_norm.toFixed(4)),
    y: parseFloat(f.centroid_norm.toFixed(4)),
    label: `${f.brand} ${f.model} ${f.rpm} RPM`,
    id: f.id,
  }))

  const scatter2 = selected.map(f => ({
    x: parseFloat(f.rmse_norm.toFixed(4)),
    y: parseFloat(f.bandwidth_norm.toFixed(4)),
    label: `${f.brand} ${f.model} ${f.rpm} RPM`,
    id: f.id,
  }))

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">So sánh đặc trưng âm thanh</h1>
          <p className="text-gray-500 text-sm mt-1">
            Chọn nhiều file từ CSDL để trực quan hóa và so sánh 4 đặc trưng âm học (tối đa 10 file)
          </p>
        </div>
        <button
          onClick={() => setShowGuide(v => !v)}
          className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 hover:bg-gray-700 rounded-lg text-xs text-gray-400 transition-colors"
        >
          <Info size={13} />
          {showGuide ? 'Ẩn hướng dẫn đọc biểu đồ' : 'Hướng dẫn đọc biểu đồ'}
        </button>
      </div>

      {/* Guide panel */}
      {showGuide && (
        <div className="bg-blue-950/30 border border-blue-800/40 rounded-xl p-5 grid grid-cols-2 gap-4">
          {Object.entries(FEATURE_FULL).map(([key, f]) => (
            <div key={key} className="space-y-1.5">
              <p className="text-xs font-semibold text-blue-300">{f.label}</p>
              <p className="text-xs text-gray-400 leading-relaxed">{f.desc}</p>
              <div className="space-y-0.5 text-xs">
                <p className="text-emerald-500">↑ {f.high}</p>
                <p className="text-gray-500">↓ {f.low}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="grid grid-cols-3 gap-4">
        {/* File picker */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4 space-y-3">
          <p className="text-sm font-semibold text-gray-300">Chọn file để so sánh ({selected.length}/10)</p>

          <div className="flex gap-2">
            <select
              value={brand}
              onChange={e => { setBrand(e.target.value); setModel('') }}
              className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-2 py-1.5 text-xs text-gray-300"
            >
              <option value="">Tất cả hãng</option>
              {brands.map(b => <option key={b} value={b}>{b}</option>)}
            </select>
            <select
              value={model}
              onChange={e => setModel(e.target.value)}
              disabled={!brand}
              className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-2 py-1.5 text-xs text-gray-300 disabled:opacity-40"
            >
              <option value="">Tất cả model</option>
              {models.map(m => <option key={m} value={m}>{m}</option>)}
            </select>
          </div>

          {loading ? (
            <div className="flex justify-center py-6"><Loader2 className="animate-spin text-blue-400" size={20} /></div>
          ) : (
            <div className="max-h-80 overflow-y-auto space-y-1">
              {filtered.length === 0 && (
                <p className="text-xs text-gray-600 py-4 text-center">Chưa có dữ liệu</p>
              )}
              {filtered.map(f => {
                const sel = !!selected.find(s => s.id === f.id)
                return (
                  <button
                    key={f.id}
                    onClick={() => toggleSelect(f)}
                    disabled={!sel && selected.length >= 10}
                    className={`w-full text-left px-3 py-2 rounded-lg text-xs transition-colors ${
                      sel
                        ? 'bg-blue-600/20 text-blue-300 border border-blue-600/30'
                        : 'text-gray-400 hover:bg-gray-800 disabled:opacity-30'
                    }`}
                  >
                    <p className="font-medium truncate">{f.filename}</p>
                    <p className="text-gray-600">{f.brand} · {f.model} · {f.rpm} RPM</p>
                  </button>
                )
              })}
            </div>
          )}

          {selected.length > 0 && (
            <div className="border-t border-gray-800 pt-3 space-y-1">
              <p className="text-xs text-gray-600">Đã chọn:</p>
              {selected.map((f, i) => (
                <div key={f.id} className="flex items-center gap-2 text-xs">
                  <span className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: COLORS[i] }} />
                  <span className="text-gray-400 truncate flex-1">{f.brand} {f.model} {f.rpm} RPM</span>
                  <button onClick={() => toggleSelect(f)} className="text-gray-600 hover:text-gray-300">
                    <X size={10} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Charts */}
        <div className="col-span-2 space-y-4">
          {selected.length < 2 ? (
            <div className="flex flex-col items-center justify-center h-64 bg-gray-900 border border-gray-800 rounded-xl">
              <BarChart2 size={40} className="text-gray-700 mb-3" />
              <p className="text-gray-500 text-sm">Chọn ít nhất 2 file để hiện biểu đồ so sánh</p>
              <p className="text-gray-600 text-xs mt-1">Gợi ý: thử chọn cùng hãng xe nhưng khác RPM, hoặc 2 hãng khác nhau</p>
            </div>
          ) : (
            <>
              {/* ── Radar chart ── */}
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                <div className="mb-1">
                  <h3 className="text-sm font-semibold text-gray-300">Biểu đồ Radar — So sánh tổng thể 4 đặc trưng</h3>
                  <p className="text-xs text-gray-500 mt-0.5">
                    Mỗi trục là một đặc trưng âm học, giá trị đã chuẩn hóa về thang 0–100.
                    Diện tích vùng tô càng lớn = âm thanh càng "nổi bật" ở đặc trưng đó.
                    Các file có hình dạng giống nhau = âm thanh tương đồng.
                  </p>
                </div>
                <div className="grid grid-cols-4 gap-2 my-3">
                  {Object.entries(FEATURE_FULL).map(([k, v]) => (
                    <div key={k} className="bg-gray-800/50 rounded-lg px-2.5 py-2 text-xs">
                      <p className="text-gray-200 font-semibold">{k}</p>
                      <p className="text-gray-500 mt-0.5 leading-tight">{v.desc.split('.')[0]}.</p>
                    </div>
                  ))}
                </div>
                <ResponsiveContainer width="100%" height={260}>
                  <RadarChart data={radarData}>
                    <PolarGrid stroke="#374151" />
                    <PolarAngleAxis dataKey="feature" tick={{ fill: '#9ca3af', fontSize: 12 }} />
                    <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#6b7280', fontSize: 9 }} tickFormatter={v => `${v}`} />
                    {selected.map((f, i) => (
                      <Radar
                        key={f.id}
                        name={`${f.brand} ${f.model} ${f.rpm} RPM`}
                        dataKey={`${f.brand} ${f.model} ${f.rpm}`}
                        stroke={COLORS[i]}
                        fill={COLORS[i]}
                        fillOpacity={0.15}
                        strokeWidth={2}
                      />
                    ))}
                    <Tooltip
                      contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8, fontSize: 11 }}
                      formatter={(v: number) => [`${v}%`]}
                    />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                  </RadarChart>
                </ResponsiveContainer>
                <RadarInsight selected={selected} />
              </div>

              <div className="grid grid-cols-2 gap-4">
                {/* ── Scatter 1: ZCR vs Centroid ── */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                  <h3 className="text-sm font-semibold text-gray-300">
                    Tần suất đổi dấu (ZCR) vs Trọng tâm tần số (Centroid)
                  </h3>
                  <p className="text-xs text-gray-500 mt-1 mb-3 leading-relaxed">
                    Trục ngang = ZCR (dao động nhiều/ít). Trục dọc = Centroid (thiên về tần cao/thấp).
                    Điểm ở <span className="text-amber-400">góc trên phải</span>: âm phức tạp &amp; sắc.
                    Điểm ở <span className="text-blue-400">góc dưới trái</span>: âm êm &amp; trầm.
                  </p>
                  <ResponsiveContainer width="100%" height={180}>
                    <ScatterChart margin={{ bottom: 16, left: 8 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
                      <XAxis dataKey="x" name="ZCR" type="number" tick={{ fill: '#6b7280', fontSize: 10 }}
                        label={{ value: 'ZCR (tần suất đổi dấu)', position: 'insideBottom', offset: -8, fill: '#6b7280', fontSize: 10 }} />
                      <YAxis dataKey="y" name="Centroid" type="number" tick={{ fill: '#6b7280', fontSize: 10 }}
                        label={{ value: 'Centroid (trọng tâm tần số)', angle: -90, position: 'insideLeft', offset: 12, fill: '#6b7280', fontSize: 10 }} />
                      <ZAxis range={[50, 50]} />
                      <Tooltip cursor={{ strokeDasharray: '3 3' }}
                        content={({ payload }) => {
                          if (!payload?.length) return null
                          const d = payload[0]?.payload
                          return (
                            <div className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-xs space-y-1">
                              <p className="text-gray-200 font-medium">{d?.label}</p>
                              <p className="text-gray-400">ZCR: <span className="text-white">{d?.x}</span> — dao động {d?.x > 0.5 ? 'nhiều (phức tạp)' : 'ít (êm ái)'}</p>
                              <p className="text-gray-400">Centroid: <span className="text-white">{d?.y}</span> — thiên về {d?.y > 0.5 ? 'tần số cao (sắc)' : 'tần số thấp (trầm)'}</p>
                            </div>
                          )
                        }}
                      />
                      {scatter1.map((point, i) => (
                        <Scatter key={point.id} data={[point]} fill={COLORS[i]} name={point.label} />
                      ))}
                    </ScatterChart>
                  </ResponsiveContainer>
                  <ScatterInsight
                    selected={selected}
                    xKey="zcr_norm" yKey="centroid_norm"
                    xLabel="ZCR" yLabel="Centroid"
                    interpretation={{
                      clustered: 'các động cơ có kiểu dao động và đặc tính tần số tương tự nhau.',
                      spread: 'các động cơ có sự khác biệt rõ về mức độ dao động và tông âm.',
                      xHigh: 'nhiều dao động phụ, âm thanh phức tạp hơn',
                      yHigh: 'năng lượng tập trung ở tần số cao, âm sắc sáng hơn',
                    }}
                  />
                </div>

                {/* ── Scatter 2: RMSE vs Bandwidth ── */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                  <h3 className="text-sm font-semibold text-gray-300">
                    Năng lượng âm (RMSE) vs Độ rộng dải tần (Bandwidth)
                  </h3>
                  <p className="text-xs text-gray-500 mt-1 mb-3 leading-relaxed">
                    Trục ngang = RMSE (âm to/nhỏ). Trục dọc = Bandwidth (phổ rộng/hẹp).
                    Điểm ở <span className="text-amber-400">góc trên phải</span>: động cơ mạnh &amp; phức tạp.
                    Điểm ở <span className="text-blue-400">góc dưới trái</span>: động cơ nhẹ nhàng &amp; đơn giản.
                  </p>
                  <ResponsiveContainer width="100%" height={180}>
                    <ScatterChart margin={{ bottom: 16, left: 8 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
                      <XAxis dataKey="x" name="RMSE" type="number" tick={{ fill: '#6b7280', fontSize: 10 }}
                        label={{ value: 'RMSE (năng lượng âm)', position: 'insideBottom', offset: -8, fill: '#6b7280', fontSize: 10 }} />
                      <YAxis dataKey="y" name="Bandwidth" type="number" tick={{ fill: '#6b7280', fontSize: 10 }}
                        label={{ value: 'Bandwidth (độ rộng dải tần)', angle: -90, position: 'insideLeft', offset: 12, fill: '#6b7280', fontSize: 10 }} />
                      <ZAxis range={[50, 50]} />
                      <Tooltip cursor={{ strokeDasharray: '3 3' }}
                        content={({ payload }) => {
                          if (!payload?.length) return null
                          const d = payload[0]?.payload
                          return (
                            <div className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-xs space-y-1">
                              <p className="text-gray-200 font-medium">{d?.label}</p>
                              <p className="text-gray-400">RMSE: <span className="text-white">{d?.x}</span> — năng lượng {d?.x > 0.5 ? 'lớn (tải cao)' : 'thấp (nhẹ nhàng)'}</p>
                              <p className="text-gray-400">Bandwidth: <span className="text-white">{d?.y}</span> — phổ {d?.y > 0.5 ? 'rộng (nhiều thành phần)' : 'hẹp (đơn giản, ổn định)'}</p>
                            </div>
                          )
                        }}
                      />
                      {scatter2.map((point, i) => (
                        <Scatter key={point.id} data={[point]} fill={COLORS[i]} name={point.label} />
                      ))}
                    </ScatterChart>
                  </ResponsiveContainer>
                  <ScatterInsight
                    selected={selected}
                    xKey="rmse_norm" yKey="bandwidth_norm"
                    xLabel="RMSE" yLabel="Bandwidth"
                    interpretation={{
                      clustered: 'các động cơ có mức năng lượng và độ phức tạp phổ tần tương đương nhau.',
                      spread: 'có sự chênh lệch đáng kể về công suất hoạt động hoặc mức độ phức tạp của âm thanh.',
                      xHigh: 'động cơ đang chịu tải lớn hoặc vòng tua cao',
                      yHigh: 'phổ tần trải rộng, có thể do nhiều bộ phận rung đồng thời',
                    }}
                  />
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
