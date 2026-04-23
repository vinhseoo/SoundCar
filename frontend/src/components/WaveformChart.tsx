import { useMemo } from 'react'

interface Props {
  samples: number[]
  height?: number
  color?: string
}

export default function WaveformChart({ samples, height = 80, color = '#3b82f6' }: Props) {
  const points = useMemo(() => {
    if (!samples.length) return ''
    const w = 800
    const h = height
    const mid = h / 2
    const step = w / samples.length
    return samples
      .map((v, i) => `${i * step},${mid - v * mid * 0.9}`)
      .join(' ')
  }, [samples, height])

  return (
    <svg
      viewBox={`0 0 800 ${height}`}
      className="w-full"
      style={{ height }}
      preserveAspectRatio="none"
    >
      <line x1="0" y1={height / 2} x2="800" y2={height / 2} stroke="#374151" strokeWidth="0.5" />
      <polyline
        points={points}
        fill="none"
        stroke={color}
        strokeWidth="1"
        opacity="0.9"
      />
    </svg>
  )
}
