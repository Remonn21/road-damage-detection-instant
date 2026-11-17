import { useEffect, useRef, useState } from 'react'
import { predict } from '../api'
import type { Prediction } from '../types'

export function usePrediction() {
  const [photoUrl, setPhotoUrl] = useState<string | null>(null)
  const [result, setResult] = useState<Prediction | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [checking, setChecking] = useState(false)
  const latestRequest = useRef<AbortController | null>(null)

  useEffect(() => {
    if (!photoUrl) return
    return () => URL.revokeObjectURL(photoUrl)
  }, [photoUrl])

  async function check(file: File) {
    // a slow old answer shouldn't overwrite a newer photo
    latestRequest.current?.abort()
    const request = new AbortController()
    latestRequest.current = request

    setPhotoUrl(URL.createObjectURL(file))
    setResult(null)
    setError(null)
    setChecking(true)
    try {
      setResult(await predict(file, request.signal))
    } catch (failure) {
      if (request.signal.aborted) return
      setPhotoUrl(null)
      setError(failure instanceof TypeError ? 'Could not reach the server. Check that it is running, then try again.' : (failure as Error).message)
    }
    if (!request.signal.aborted) setChecking(false)
  }

  return { photoUrl, result, error, checking, check }
}
