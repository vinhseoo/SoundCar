import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export default api

// --- Types ---
export interface AudioFile {
  id: number
  filename: string
  brand: string
  model: string
  rpm: number
  file_path: string
  zcr: number
  rmse: number
  centroid: number
  bandwidth: number
  zcr_norm: number
  rmse_norm: number
  centroid_norm: number
  bandwidth_norm: number
}

export interface Stats {
  total_files: number
  total_brands: number
  total_models: number
  rpm_distribution: { rpm: number; count: number }[]
  brand_distribution: { brand: string; count: number }[]
}

export interface FeatureTimeseries {
  times: number[]
  zcr: number[]
  rmse: number[]
  centroid: number[]
  bandwidth: number[]
}

export interface FileFeatures {
  summary: { zcr: number; rmse: number; centroid: number; bandwidth: number }
  timeseries: FeatureTimeseries
  waveform: { samples: number[]; sample_rate: number; duration: number }
}

export interface SearchResult {
  query_filename: string
  query_features: FileFeatures
  query_vector_raw: { zcr: number; rmse: number; centroid: number; bandwidth: number }
  query_vector_normalized: { zcr_norm: number; rmse_norm: number; centroid_norm: number; bandwidth_norm: number }
  total_compared: number
  intermediate_steps: {
    id: number; filename: string; brand: string; model: string; rpm: number; similarity: number
    vector: { zcr_norm: number; rmse_norm: number; centroid_norm: number; bandwidth_norm: number }
  }[]
  results: (AudioFile & { similarity: number })[]
}

// --- API calls ---
export const apiGetStats = () => api.get<Stats>('/stats').then(r => r.data)
export const apiInitDb = () => api.post<{ message: string; total: number }>('/init-db').then(r => r.data)
export const apiInitStatus = () => api.get<{ initialized: boolean } & Stats>('/init-status').then(r => r.data)
export const apiListFiles = (params?: { brand?: string; model?: string; rpm?: number }) =>
  api.get<AudioFile[]>('/files', { params }).then(r => r.data)
export const apiGetFile = (id: number) => api.get<AudioFile>(`/files/${id}`).then(r => r.data)
export const apiGetFileFeatures = (id: number) => api.get<FileFeatures>(`/files/${id}/features`).then(r => r.data)
export const apiStreamAudio = (id: number) => `/api/audio/${id}`
export const apiGetBrands = () => api.get<string[]>('/brands').then(r => r.data)
export const apiGetModels = (brand: string) => api.get<string[]>(`/brands/${encodeURIComponent(brand)}/models`).then(r => r.data)
export const apiSearch = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return api.post<SearchResult>('/search', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000,
  }).then(r => r.data)
}
