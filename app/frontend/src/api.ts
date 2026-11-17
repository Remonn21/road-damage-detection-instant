import type { Health, Prediction } from './types'

async function errorMessage(response: Response) {
  const body = await response.json().catch(() => null)
  return body?.detail ?? `The server returned an error (${response.status}). Try again.`
}

export async function getHealth(): Promise<Health> {
  const response = await fetch('/api/health')
  if (!response.ok) throw new Error(await errorMessage(response))
  return response.json()
}

export async function predict(file: File, signal: AbortSignal): Promise<Prediction> {
  const form = new FormData()
  form.append('file', file)
  const response = await fetch('/api/predict', { method: 'POST', body: form, signal })
  if (!response.ok) throw new Error(await errorMessage(response))
  return response.json()
}
