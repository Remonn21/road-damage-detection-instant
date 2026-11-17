const PORTFOLIO_URL = import.meta.env.VITE_PORTFOLIO_URL

export default function SiteHeader() {
  return (
    <header className="flex flex-col items-center gap-6 px-4 pt-6 pb-10 text-center">
      <nav className="flex w-full max-w-5xl items-center justify-between">
        <span className="font-mono text-sm text-on-surface-variant">road damage detector</span>
        <a
          href={PORTFOLIO_URL}
          target="_blank"
          rel="noreferrer"
          className="rounded-full border border-accent/40 px-4 py-1.5 text-sm font-medium text-accent transition hover:border-accent hover:shadow-[0_0_15px_rgba(0,255,153,0.3)] focus-visible:outline-2 focus-visible:outline-accent"
        >
          Portfolio ↗
        </a>
      </nav>
      <div className="flex flex-col items-center gap-3 pt-6">
        <span className="font-mono text-xs tracking-widest text-accent uppercase">YOLO26s · ONNX Runtime · FastAPI</span>
        <h1 className="font-display text-4xl leading-tight font-bold tracking-tight md:text-6xl">
          Road Damage <span className="text-accent">Detector</span>
        </h1>
        <p className="max-w-xl text-on-surface-variant">Detect potholes and cracks in road photos.</p>
      </div>
    </header>
  )
}
