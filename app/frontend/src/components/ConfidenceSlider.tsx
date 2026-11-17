import { percent } from '../classColors'

type Props = { value: number; min: number; onChange: (value: number) => void }

export default function ConfidenceSlider({ value, min, onChange }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor="confidence" className="flex justify-between font-display font-semibold">
        <span>Minimum confidence</span>
        <output htmlFor="confidence" className="font-mono text-accent tabular-nums">{percent(value)}</output>
      </label>
      <input
        id="confidence"
        type="range"
        min={min}
        max={0.95}
        step={0.05}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="w-full accent-accent"
      />
      <p className="text-sm text-on-surface-variant">Lower raises recall, higher raises precision.</p>
    </div>
  )
}
