import { useState } from 'react'
import ConfidenceSlider from './components/ConfidenceSlider'
import DetectionList from './components/DetectionList'
import DetectionView from './components/DetectionView'
import ModelNotice from './components/ModelNotice'
import SiteHeader from './components/SiteHeader'
import StatusMessage from './components/StatusMessage'
import UploadDropzone from './components/UploadDropzone'
import { useHealth } from './hooks/useHealth'
import { usePrediction } from './hooks/usePrediction'

export default function App() {
  const { health, error: healthError } = useHealth()
  const { photoUrl, result, error, checking, check } = usePrediction()
  const [chosen, setChosen] = useState<number | null>(null)

  const threshold = chosen ?? health?.default_confidence ?? 0.25
  const all = result?.detections ?? []
  const shown = all.filter((d) => d.confidence >= threshold)

  return (
    <div className="grid-pattern min-h-screen">
      <SiteHeader />

      <main className="mx-auto grid max-w-5xl gap-6 px-4 pb-10 md:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <section className="glass-card flex flex-col gap-4 rounded-xl p-4" aria-label="Photo">
          <UploadDropzone onFile={check} hasPhoto={photoUrl !== null} />
          <StatusMessage error={healthError ?? error} />
          {photoUrl && <DetectionView photoUrl={photoUrl} result={result} shown={shown} checking={checking} />}
        </section>

        <section className="glass-card flex flex-col gap-5 rounded-xl p-5" aria-label="Result" aria-live="polite">
          {health && <ConfidenceSlider value={threshold} min={health.min_confidence} onChange={setChosen} />}
          {result && <DetectionList shown={shown} hiddenCount={all.length - shown.length} threshold={threshold} />}
          {result && <p className="font-mono text-xs text-outline">inference {(result.inference_ms / 1000).toFixed(2)} s</p>}
          {!photoUrl && !healthError && <p className="text-on-surface-variant">Boxes and a list of detections appear here.</p>}
        </section>
      </main>

      {health && (
        <div className="mx-auto max-w-5xl px-4 pb-10">
          <ModelNotice health={health} />
        </div>
      )}
    </div>
  )
}
