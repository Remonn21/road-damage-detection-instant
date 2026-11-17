const COLORS: Record<string, string> = {
  alligator: '#e8590c',
  block: '#7048e8',
  crack: '#1c7ed6',
  edge: '#868e96',
  longitudinal: '#0ca678',
  pothole: '#e03131',
  transverse: '#d97706',
}

export const colorFor = (label: string) => COLORS[label] ?? '#495057'

export const percent = (value: number) => `${Math.round(value * 100)}%`
