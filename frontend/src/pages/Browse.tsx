import { useEffect, useRef, useState } from 'react'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from 'recharts'
import { ChevronRight, ChevronDown, Music, Play, Pause, Loader2 } from 'lucide-react'
import {
  apiGetBrands, apiGetModels, apiListFiles, apiGetFileFeatures, apiStreamAudio,
  type AudioFile, type FileFeatures,
} from '../api/client'
import WaveformChart from '../components/WaveformChart'
import FeatureBar from '../components/FeatureBar'

const RPM_LEVELS = [1000, 1500, 2000]
const FEATURES = [
  { key: 'zcr',       label: 'Zero-Crossing Rate',  color: '#3b82f6' },
  { key: 'rmse',      label: 'RMSE Energy',          color: '#8b5cf6' },
  { key: 'centroid',  label: 'Spectral Centroid',    color: '#10b981' },
  { key: 'bandwidth', label: 'Spectral Bandwidth',   color: '#f59e0b' },
]

export default function Browse() {
  const [brands, setBrands] = useState<string[]>([])
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})
  const [models, setModels] = useState<Record<string, string[]>>({})
  const [files, setFiles] = useState<Record<string, AudioFile[]>>({})
  const [selectedFile, setSelectedFile] = useState<AudioFile | null>(null)
  const [fileFeatures, setFileFeatures] = useState<FileFeatures | null>(null)
  const [loadingFeatures, setLoadingFeatures] = useState(false)
  const [isPlaying, setIsPlaying] = useState(false)
  const audioRef = useRef<HTMLAudioElement>(null)

  useEffect(() => {
    apiGetBrands().then(setBrands).catch(console.error)
  }, [])

  const toggleBrand = async (brand: string) => {
    const key = `brand:${brand}`
    if (!expanded[key]) {
      if (!models[brand]) {
        const m = await apiGetModels(brand)
        setModels(prev => ({ ...prev, [brand]: m }))
      }
    }
    setExpanded(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const toggleModel = async (brand: string, model: string) => {
    const key = `model:${brand}:${model}`
    if (!expanded[key]) {
      const fileKey = `${brand}:${model}`
      if (!files[fileKey]) {
        const f = await apiListFiles({ brand, model })
        setFiles(prev => ({ ...prev, [fileKey]: f }))
      }
    }
    setExpanded(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const selectFile = async (file: AudioFile) => {
    setSelectedFile(file)
    setFileFeatures(null)
    setLoadingFeatures(true)
    setIsPlaying(false)
    if (audioRef.current) audioRef.current.pause()
    try {
      const f = await apiGetFileFeatures(file.id)
      setFileFeatures(f)
    } catch (e) {
      console.error(e)
    } finally {
      setLoadingFeatures(false)
    }
  }

  const togglePlay = () => {
    if (!audioRef.current) return
    if (isPlaying) {
      audioRef.current.pause()
      setIsPlaying(false)
    } else {
      audioRef.current.play()
      setIsPlaying(true)
    }
  }

  const filesByRpm = (brand: string, model: string) => {
    const all = files[`${brand}:${model}`] || []
    return RPM_LEVELS.reduce((acc, rpm) => {
      acc[rpm] = all.filter(f => f.rpm === rpm)
      return acc
    }, {} as Record<number, AudioFile[]>)
  }

  const timeseriesData = fileFeatures
    ? fileFeatures.timeseries.times.map((t, i) => ({
        t: parseFloat(t.toFixed(2)),
        zcr: fileFeatures.timeseries.zcr[i],
        rmse: fileFeatures.timeseries.rmse[i],
        centroid: fileFeatures.timeseries.centroid[i] / 10000,
        bandwidth: fileFeatures.timeseries.bandwidth[i] / 10000,
      }))
    : []

  return (
    <div className="flex h-full">
      {/* Tree panel */}
      <div className="w-64 flex-shrink-0 bg-gray-900 border-r border-gray-800 overflow-y-auto">
        <div className="p-4 border-b border-gray-800">
          <h2 className="text-sm font-semibold text-gray-300">Duyệt CSDL</h2>
          <p className="text-xs text-gray-600 mt-0.5">Brand → Model → RPM</p>
        </div>
        <div className="py-2">
          {brands.length === 0 && (
            <p className="text-xs text-gray-600 px-4 py-3">
              Chưa có dữ liệu. Hãy khởi tạo DB từ Dashboard.
            </p>
          )}
          {brands.map(brand => (
            <div key={brand}>
              <button
                onClick={() => toggleBrand(brand)}
                className="w-full flex items-center gap-2 px-4 py-2 text-sm text-gray-300 hover:bg-gray-800 transition-colors"
              >
                {expanded[`brand:${brand}`] ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                <span className="font-medium">{brand}</span>
              </button>

              {expanded[`brand:${brand}`] && (models[brand] || []).map(model => (
                <div key={model}>
                  <button
                    onClick={() => toggleModel(brand, model)}
                    className="w-full flex items-center gap-2 pl-8 pr-4 py-1.5 text-sm text-gray-400 hover:bg-gray-800 transition-colors"
                  >
                    {expanded[`model:${brand}:${model}`] ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
                    {model}
                  </button>

                  {expanded[`model:${brand}:${model}`] &&
                    RPM_LEVELS.map(rpm => {
                      const rpmFiles = filesByRpm(brand, model)[rpm] || []
                      if (!rpmFiles.length) return null
                      return (
                        <div key={rpm}>
                          <p className="pl-14 pr-4 py-1 text-xs text-gray-600 uppercase">{rpm} RPM</p>
                          {rpmFiles.map(f => (
                            <button
                              key={f.id}
                              onClick={() => selectFile(f)}
                              className={`w-full flex items-center gap-2 pl-16 pr-4 py-1.5 text-xs transition-colors ${
                                selectedFile?.id === f.id
                                  ? 'bg-blue-600/20 text-blue-300'
                                  : 'text-gray-500 hover:text-gray-200 hover:bg-gray-800'
                              }`}
                            >
                              <Music size={10} className="flex-shrink-0" />
                              <span className="truncate">{f.filename}</span>
                            </button>
                          ))}
                        </div>
                      )
                    })
                  }
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>

      {/* Detail panel */}
      <div className="flex-1 overflow-y-auto p-6">
        {!selectedFile ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <Music size={48} className="text-gray-700 mb-4" />
            <p className="text-gray-500">Chọn một file từ danh sách bên trái để xem chi tiết</p>
          </div>
        ) : (
          <div className="space-y-5 max-w-3xl">
            {/* File info */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <div className="flex items-start justify-between">
                <div>
                  <h2 className="text-white font-semibold">{selectedFile.filename}</h2>
                  <p className="text-gray-500 text-sm mt-1">
                    {selectedFile.brand} · {selectedFile.model} · {selectedFile.rpm} RPM
                  </p>
                </div>
                <button
                  onClick={togglePlay}
                  className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg text-sm font-medium transition-colors"
                >
                  {isPlaying ? <Pause size={14} /> : <Play size={14} />}
                  {isPlaying ? 'Pause' : 'Play'}
                </button>
              </div>
              <audio
                ref={audioRef}
                src={apiStreamAudio(selectedFile.id)}
                onEnded={() => setIsPlaying(false)}
                className="hidden"
              />
            </div>

            {loadingFeatures ? (
              <div className="flex items-center justify-center h-40">
                <Loader2 className="animate-spin text-blue-400" size={24} />
              </div>
            ) : fileFeatures ? (
              <>
                {/* Waveform */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                  <h3 className="text-sm font-semibold text-gray-300 mb-3">Dạng sóng âm thanh</h3>
                  <div className="bg-gray-950 rounded-lg p-3">
                    <WaveformChart samples={fileFeatures.waveform.samples} height={80} />
                  </div>
                  <p className="text-xs text-gray-600 mt-2">
                    Sample rate: {fileFeatures.waveform.sample_rate} Hz · Duration: {fileFeatures.waveform.duration.toFixed(1)}s
                  </p>
                </div>

                {/* Feature summary bars */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                  <h3 className="text-sm font-semibold text-gray-300 mb-4">Đặc trưng âm thanh</h3>
                  <div className="space-y-4">
                    <FeatureBar
                      label="Zero-Crossing Rate (ZCR)"
                      value={fileFeatures.summary.zcr}
                      normValue={selectedFile.zcr_norm}
                      color="#3b82f6"
                    />
                    <FeatureBar
                      label="RMSE Energy"
                      value={fileFeatures.summary.rmse}
                      normValue={selectedFile.rmse_norm}
                      color="#8b5cf6"
                    />
                    <FeatureBar
                      label="Spectral Centroid"
                      value={fileFeatures.summary.centroid}
                      normValue={selectedFile.centroid_norm}
                      unit=" Hz"
                      color="#10b981"
                    />
                    <FeatureBar
                      label="Spectral Bandwidth"
                      value={fileFeatures.summary.bandwidth}
                      normValue={selectedFile.bandwidth_norm}
                      unit=" Hz"
                      color="#f59e0b"
                    />
                  </div>
                </div>

                {/* Feature timeseries chart */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
                  <h3 className="text-sm font-semibold text-gray-300 mb-1">Biến thiên đặc trưng theo thời gian</h3>
                  <p className="text-xs text-gray-600 mb-4">Centroid & Bandwidth đã chia 10,000 để hiển thị cùng tỷ lệ</p>
                  <ResponsiveContainer width="100%" height={200}>
                    <LineChart data={timeseriesData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
                      <XAxis dataKey="t" tick={{ fill: '#6b7280', fontSize: 11 }} tickFormatter={v => `${v}s`} />
                      <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} />
                      <Tooltip
                        contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8, fontSize: 11 }}
                        labelFormatter={v => `t = ${v}s`}
                      />
                      {FEATURES.map(f => (
                        <Line
                          key={f.key}
                          type="monotone"
                          dataKey={f.key}
                          stroke={f.color}
                          dot={false}
                          strokeWidth={1.5}
                          name={f.label}
                        />
                      ))}
                    </LineChart>
                  </ResponsiveContainer>
                  <div className="flex flex-wrap gap-4 mt-3">
                    {FEATURES.map(f => (
                      <div key={f.key} className="flex items-center gap-1.5">
                        <span className="w-3 h-0.5 inline-block rounded" style={{ backgroundColor: f.color }} />
                        <span className="text-xs text-gray-500">{f.label}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            ) : null}
          </div>
        )}
      </div>
    </div>
  )
}
