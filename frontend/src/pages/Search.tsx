import { useRef, useState } from 'react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell, Legend,
} from 'recharts'
import { Upload, Search as SearchIcon, Play, Pause, Loader2, FileAudio, ChevronDown, ChevronUp } from 'lucide-react'
import { apiSearch, apiStreamAudio, type SearchResult } from '../api/client'
import WaveformChart from '../components/WaveformChart'
import FeatureBar from '../components/FeatureBar'

const RESULT_COLORS = ['#f59e0b', '#9ca3af', '#cd7c32', '#6366f1', '#10b981']
const FEATURE_KEYS = ['zcr_norm', 'rmse_norm', 'centroid_norm', 'bandwidth_norm'] as const
const FEATURE_LABELS = ['ZCR', 'RMSE', 'Centroid', 'Bandwidth']

export default function Search() {
  const [dragOver, setDragOver] = useState(false)
  const [file, setFile] = useState<File | null>(null)
  const [searching, setSearching] = useState(false)
  const [result, setResult] = useState<SearchResult | null>(null)
  const [error, setError] = useState('')
  const [playingId, setPlayingId] = useState<number | null>(null)
  const [showIntermediate, setShowIntermediate] = useState(false)
  const audioRefs = useRef<Record<string, HTMLAudioElement>>({})
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = (f: File) => {
    setFile(f)
    setResult(null)
    setError('')
  }

  const handleSearch = async () => {
    if (!file) return
    setSearching(true)
    setError('')
    try {
      const res = await apiSearch(file)
      setResult(res)
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Lỗi khi tìm kiếm. Hãy chắc chắn backend đang chạy và DB đã khởi tạo.')
    } finally {
      setSearching(false)
    }
  }

  const togglePlay = (id: number) => {
    const key = String(id)
    if (playingId === id) {
      audioRefs.current[key]?.pause()
      setPlayingId(null)
    } else {
      Object.values(audioRefs.current).forEach(a => a.pause())
      setPlayingId(id)
      audioRefs.current[key]?.play()
    }
  }

  // Radar chart data: query + top-5
  const radarData = result
    ? FEATURE_LABELS.map((label, i) => {
        const key = FEATURE_KEYS[i]
        const obj: Record<string, number | string> = { feature: label }
        obj['Query'] = parseFloat((result.query_vector_normalized[key] * 100).toFixed(1))
        result.results.forEach((r, ri) => {
          obj[`#${ri + 1} ${r.brand}`] = parseFloat((r[key] * 100).toFixed(1))
        })
        return obj
      })
    : []

  // Bar chart: similarity scores
  const barData = result?.results.map((r, i) => ({
    name: `#${i + 1}`,
    label: `${r.brand} ${r.model}`,
    similarity: parseFloat((r.similarity * 100).toFixed(2)),
  })) || []

  const similarityColor = (sim: number) => {
    if (sim >= 0.99) return 'text-emerald-400'
    if (sim >= 0.95) return 'text-blue-400'
    if (sim >= 0.85) return 'text-amber-400'
    return 'text-gray-400'
  }

  return (
    <div className="p-6 space-y-6 max-w-5xl">
      <div>
        <h1 className="text-2xl font-bold text-white">Tìm kiếm</h1>
        <p className="text-gray-500 text-sm mt-1">Upload file âm thanh để tìm 5 tiếng động cơ tương đồng nhất</p>
      </div>

      {/* Upload zone */}
      <div
        onDragOver={e => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={e => { e.preventDefault(); setDragOver(false); const f = e.dataTransfer.files[0]; if (f) handleFile(f) }}
        onClick={() => inputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          dragOver ? 'border-blue-500 bg-blue-950/20' : 'border-gray-700 hover:border-gray-500'
        }`}
      >
        <input ref={inputRef} type="file" accept=".wav,.mp3,.ogg,.flac" className="hidden" onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f) }} />
        <Upload size={32} className="mx-auto text-gray-600 mb-3" />
        {file ? (
          <div>
            <p className="text-blue-300 font-medium">{file.name}</p>
            <p className="text-gray-600 text-sm mt-1">{(file.size / 1024).toFixed(1)} KB</p>
          </div>
        ) : (
          <div>
            <p className="text-gray-400">Kéo thả file .wav hoặc click để chọn</p>
            <p className="text-gray-600 text-sm mt-1">Hỗ trợ: .wav, .mp3, .ogg, .flac</p>
          </div>
        )}
      </div>

      {file && (
        <button
          onClick={handleSearch}
          disabled={searching}
          className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-60 rounded-lg font-medium text-sm transition-colors"
        >
          {searching ? <Loader2 size={16} className="animate-spin" /> : <SearchIcon size={16} />}
          {searching ? 'Đang tìm kiếm...' : 'Tìm kiếm'}
        </button>
      )}

      {error && (
        <div className="bg-red-950/40 border border-red-800/50 rounded-xl p-4 text-red-300 text-sm">{error}</div>
      )}

      {result && (
        <>
          {/* Query info */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-4">
              <FileAudio size={16} className="text-blue-400" />
              <h2 className="text-sm font-semibold text-gray-300">File query: {result.query_filename}</h2>
            </div>

            <div className="grid grid-cols-2 gap-4">
              {/* Waveform */}
              <div>
                <p className="text-xs text-gray-600 mb-2">Dạng sóng</p>
                <div className="bg-gray-950 rounded-lg p-2">
                  <WaveformChart samples={result.query_features.waveform.samples} height={64} color="#3b82f6" />
                </div>
              </div>
              {/* Raw features */}
              <div className="space-y-3">
                <p className="text-xs text-gray-600">Đặc trưng trích xuất</p>
                <FeatureBar label="ZCR" value={result.query_vector_raw.zcr} normValue={result.query_vector_normalized.zcr_norm} color="#3b82f6" />
                <FeatureBar label="RMSE" value={result.query_vector_raw.rmse} normValue={result.query_vector_normalized.rmse_norm} color="#8b5cf6" />
                <FeatureBar label="Centroid" value={result.query_vector_raw.centroid} normValue={result.query_vector_normalized.centroid_norm} unit=" Hz" color="#10b981" />
                <FeatureBar label="Bandwidth" value={result.query_vector_raw.bandwidth} normValue={result.query_vector_normalized.bandwidth_norm} unit=" Hz" color="#f59e0b" />
              </div>
            </div>

            <p className="text-xs text-gray-600 mt-3">
              So sánh với <span className="text-gray-400 font-medium">{result.total_compared}</span> file trong database
            </p>
          </div>

          {/* Top 5 results */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <h2 className="text-sm font-semibold text-gray-300 mb-4">Top 5 kết quả tương đồng nhất</h2>
            <div className="space-y-3">
              {result.results.map((r, i) => (
                <div key={r.id} className="flex items-center gap-4 bg-gray-950 rounded-lg p-4 border border-gray-800">
                  <div
                    className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0"
                    style={{ backgroundColor: RESULT_COLORS[i] + '33', color: RESULT_COLORS[i] }}
                  >
                    {i + 1}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium truncate">{r.filename}</p>
                    <p className="text-gray-500 text-xs">{r.brand} · {r.model} · {r.rpm} RPM</p>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <p className={`text-lg font-bold ${similarityColor(r.similarity)}`}>
                      {(r.similarity * 100).toFixed(2)}%
                    </p>
                    <p className="text-xs text-gray-600">similarity</p>
                  </div>
                  <button
                    onClick={() => togglePlay(r.id)}
                    className="w-9 h-9 rounded-full bg-gray-700 hover:bg-gray-600 flex items-center justify-center flex-shrink-0 transition-colors"
                  >
                    {playingId === r.id ? <Pause size={14} /> : <Play size={14} />}
                  </button>
                  <audio
                    ref={el => { if (el) audioRefs.current[String(r.id)] = el }}
                    src={apiStreamAudio(r.id)}
                    onEnded={() => setPlayingId(null)}
                    className="hidden"
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Charts */}
          <div className="grid grid-cols-2 gap-4">
            {/* Similarity bar chart */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-gray-300 mb-4">Điểm tương đồng (%)</h3>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={barData} barSize={32}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
                  <XAxis dataKey="name" tick={{ fill: '#9ca3af', fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fill: '#9ca3af', fontSize: 12 }} tickFormatter={v => `${v}%`} />
                  <Tooltip
                    contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8, fontSize: 12 }}
                    formatter={(v) => [`${v}%`, 'Similarity']}
                    labelFormatter={(_, payload) => payload?.[0]?.payload.label || ''}
                  />
                  <Bar dataKey="similarity" radius={[4, 4, 0, 0]}>
                    {barData.map((_, i) => <Cell key={i} fill={RESULT_COLORS[i]} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Radar chart */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-gray-300 mb-4">So sánh đặc trưng (radar)</h3>
              <ResponsiveContainer width="100%" height={180}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#374151" />
                  <PolarAngleAxis dataKey="feature" tick={{ fill: '#9ca3af', fontSize: 11 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#6b7280', fontSize: 9 }} />
                  <Radar name="Query" dataKey="Query" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.2} strokeWidth={2} />
                  {result.results.slice(0, 2).map((r, i) => (
                    <Radar
                      key={r.id}
                      name={`#${i + 1} ${r.brand}`}
                      dataKey={`#${i + 1} ${r.brand}`}
                      stroke={RESULT_COLORS[i]}
                      fill={RESULT_COLORS[i]}
                      fillOpacity={0.1}
                      strokeWidth={1.5}
                    />
                  ))}
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Intermediate steps */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
            <button
              onClick={() => setShowIntermediate(v => !v)}
              className="w-full flex items-center justify-between px-5 py-3 text-sm font-medium text-gray-300 hover:bg-gray-800 transition-colors"
            >
              <span>Kết quả trung gian — toàn bộ {result.total_compared} file (sắp xếp giảm dần)</span>
              {showIntermediate ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
            </button>
            {showIntermediate && (
              <div className="max-h-64 overflow-y-auto border-t border-gray-800">
                <table className="w-full text-xs">
                  <thead className="sticky top-0 bg-gray-900">
                    <tr className="text-left text-gray-600">
                      <th className="px-4 py-2">Rank</th>
                      <th className="px-4 py-2">File</th>
                      <th className="px-4 py-2">Brand/Model/RPM</th>
                      <th className="px-4 py-2 text-right">Similarity</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.intermediate_steps.map((step, i) => (
                      <tr key={step.id} className={`border-t border-gray-800/50 ${i < 5 ? 'bg-blue-950/10' : ''}`}>
                        <td className="px-4 py-1.5 text-gray-600">{i + 1}</td>
                        <td className="px-4 py-1.5 text-gray-300 font-mono truncate max-w-xs">{step.filename}</td>
                        <td className="px-4 py-1.5 text-gray-500">{step.brand} · {step.model} · {step.rpm}</td>
                        <td className={`px-4 py-1.5 text-right font-mono ${i < 5 ? 'text-blue-300' : 'text-gray-600'}`}>
                          {(step.similarity * 100).toFixed(4)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}
