import { percent } from '../classColors'
import type { Health } from '../types'

const DATASET_URL = 'https://universe.roboflow.com/trafficsignssafeway/road-damage-l1ju7'
const PORTFOLIO_URL = import.meta.env.VITE_PORTFOLIO_URL

export default function ModelNotice({ health }: { health: Health }) {
  const scores = health.scores
  return (
    <footer className="flex flex-col items-center gap-3 border-t border-outline-variant/40 pt-6 text-center text-sm text-on-surface-variant">
      <p className="max-w-3xl">
        YOLO26s, trained for 100 epochs on the{' '}
        <a href={DATASET_URL} target="_blank" rel="noreferrer" className="text-accent hover:underline">
          Road Damage dataset
        </a>{' '}
        (TrafficSignsSafeway, Roboflow, 6,757 photos, CC BY 4.0). Test mAP50-95 {scores['test_mAP50-95'].toFixed(2)}, precision{' '}
        {percent(scores['test_precision_at_0.25'])} and recall {percent(scores['test_recall_at_0.25'])} at 25% confidence. Classes: {health.classes.join(', ')}.
      </p>
      <a href={PORTFOLIO_URL} target="_blank" rel="noreferrer" className="font-mono text-xs text-outline hover:text-accent">
        built by Remon Ehab ↗
      </a>
    </footer>
  )
}
