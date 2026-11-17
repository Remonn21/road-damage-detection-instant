import { colorFor, percent } from '../classColors'
import type { Detection } from '../types'

type Props = { shown: Detection[]; hiddenCount: number; threshold: number }

export default function DetectionList({ shown, hiddenCount, threshold }: Props) {
  if (shown.length === 0) {
    return (
      <p className="rounded-lg bg-surface-low p-3 text-on-surface-variant">
        <strong className="text-on-surface">No damage found at {percent(threshold)} or higher.</strong>{' '}
        {hiddenCount > 0 ? `${hiddenCount} weaker ${hiddenCount === 1 ? 'detection' : 'detections'} below the threshold.` : 'Nothing detected.'}
      </p>
    )
  }

  return (
    <div className="flex flex-col gap-2">
      <h2 className="font-display font-semibold">
        {shown.length} {shown.length === 1 ? 'detection' : 'detections'}
      </h2>
      <ul className="flex flex-col gap-1">
        {[...shown]
          .sort((a, b) => b.confidence - a.confidence)
          .map((d, i) => (
            <li key={i} className="flex items-center gap-2 rounded-md bg-surface-low px-3 py-1.5">
              <span className="size-2.5 shrink-0 rounded-full" style={{ background: colorFor(d.label) }} aria-hidden="true" />
              <span className="flex-1">{d.label}</span>
              <span className="font-mono text-sm text-on-surface-variant tabular-nums">{percent(d.confidence)}</span>
            </li>
          ))}
      </ul>
    </div>
  )
}
