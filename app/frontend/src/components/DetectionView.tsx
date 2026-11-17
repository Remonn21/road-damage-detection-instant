import { colorFor, percent } from '../classColors'
import type { Detection, Prediction } from '../types'

type Props = { photoUrl: string; result: Prediction | null; shown: Detection[]; checking: boolean }

export default function DetectionView({ photoUrl, result, shown, checking }: Props) {
  return (
    <figure className="relative overflow-hidden rounded-lg bg-surface-lowest">
      <img src={photoUrl} alt="The road photo you chose" className="block h-auto w-full" />
      {result &&
        shown.map((d, i) => {
          const [x1, y1, x2, y2] = d.box
          const color = colorFor(d.label)
          return (
            <div
              key={i}
              className="absolute border-2"
              style={{
                left: `${(x1 / result.width) * 100}%`,
                top: `${(y1 / result.height) * 100}%`,
                width: `${((x2 - x1) / result.width) * 100}%`,
                height: `${((y2 - y1) / result.height) * 100}%`,
                borderColor: color,
              }}
            >
              <span className="absolute -top-px left-0 -translate-y-full px-1 font-mono text-[11px] whitespace-nowrap text-white" style={{ background: color }}>
                {d.label} {percent(d.confidence)}
              </span>
            </div>
          )
        })}
      {checking && (
        <figcaption className="absolute inset-0 flex items-center justify-center bg-black/50 font-mono text-sm text-accent">Detecting…</figcaption>
      )}
    </figure>
  )
}
