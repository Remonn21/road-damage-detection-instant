export type Detection = {
  label: string
  confidence: number
  box: [number, number, number, number]
}

export type Prediction = {
  width: number
  height: number
  inference_ms: number
  detections: Detection[]
}

export type Health = {
  status: string
  model: string
  classes: string[]
  default_confidence: number
  min_confidence: number
  scores: Record<string, number>
}
