import { useState, type ChangeEvent, type DragEvent } from 'react'

type Props = { onFile: (file: File) => void; hasPhoto: boolean }

export default function UploadDropzone({ onFile, hasPhoto }: Props) {
  const [dragging, setDragging] = useState(false)

  function onChoose(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (file) onFile(file)
    // so the same file can be chosen again after an error
    event.target.value = ''
  }

  function onDrop(event: DragEvent) {
    event.preventDefault()
    setDragging(false)
    const file = event.dataTransfer.files[0]
    if (file) onFile(file)
  }

  return (
    <label
      onDragOver={(event) => {
        event.preventDefault()
        setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      className={`flex cursor-pointer flex-col items-center gap-1 rounded-lg border border-dashed px-4 py-6 text-center transition focus-within:ring-2 focus-within:ring-accent ${
        dragging ? 'border-accent bg-accent/5' : 'border-outline-variant hover:border-accent/60'
      }`}
    >
      <input type="file" accept="image/jpeg,image/png,image/webp,image/bmp" onChange={onChoose} className="sr-only" />
      <span className="font-display font-semibold">{hasPhoto ? 'Choose another road photo' : 'Choose a road photo'}</span>
      <span className="text-sm text-on-surface-variant">or drop one here. JPEG, PNG, WebP or BMP, up to 10 MB.</span>
    </label>
  )
}
