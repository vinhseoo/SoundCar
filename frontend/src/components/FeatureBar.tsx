interface Props {
  label: string
  value: number       // raw value
  normValue: number   // 0–1 normalized
  unit?: string
  color?: string
}

export default function FeatureBar({ label, value, normValue, unit = '', color = '#3b82f6' }: Props) {
  const pct = Math.min(Math.max(normValue * 100, 0), 100)
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs text-gray-400">
        <span>{label}</span>
        <span className="font-mono text-gray-200">{value.toFixed(4)}{unit}</span>
      </div>
      <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-500"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
    </div>
  )
}
