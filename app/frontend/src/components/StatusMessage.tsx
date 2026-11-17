type Props = { error: string | null }

export default function StatusMessage({ error }: Props) {
  if (!error) return null
  return (
    <p role="alert" className="rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-red-300">
      {error}
    </p>
  )
}
