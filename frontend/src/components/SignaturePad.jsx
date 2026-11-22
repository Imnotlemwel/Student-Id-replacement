import { useEffect, useRef } from 'react'
import { Eraser } from 'lucide-react'

export default function SignaturePad({ value, onChange }) {
  const canvasRef = useRef(null)
  const drawing = useRef(false)
  const hasInk = useRef(false)

  useEffect(() => {
    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    context.fillStyle = '#ffffff'
    context.fillRect(0, 0, canvas.width, canvas.height)
    context.strokeStyle = '#173f8a'
    context.lineWidth = 4
    context.lineCap = 'round'
    context.lineJoin = 'round'
  }, [])

  function point(event) {
    const canvas = canvasRef.current
    const rect = canvas.getBoundingClientRect()
    return { x: (event.clientX - rect.left) * canvas.width / rect.width,
      y: (event.clientY - rect.top) * canvas.height / rect.height }
  }
  function start(event) {
    event.preventDefault()
    const canvas = canvasRef.current
    canvas.setPointerCapture(event.pointerId)
    const context = canvas.getContext('2d')
    const { x, y } = point(event)
    context.beginPath(); context.moveTo(x, y)
    drawing.current = true
  }
  function move(event) {
    if (!drawing.current) return
    const context = canvasRef.current.getContext('2d')
    const { x, y } = point(event)
    context.lineTo(x, y); context.stroke()
    hasInk.current = true
    onChange(canvasRef.current.toDataURL('image/png'))
  }
  function stop(event) {
    if (!drawing.current) return
    drawing.current = false
    if (hasInk.current) onChange(canvasRef.current.toDataURL('image/png'))
    if (event?.pointerId !== undefined && canvasRef.current.hasPointerCapture(event.pointerId)) {
      canvasRef.current.releasePointerCapture(event.pointerId)
    }
  }
  function clear() {
    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    context.fillStyle = '#ffffff'; context.fillRect(0, 0, canvas.width, canvas.height)
    hasInk.current = false
    onChange('')
  }

  return <div className="space-y-2"><div className="overflow-hidden border border-slate-300 bg-white"><canvas ref={canvasRef} width={800} height={240} className="block h-28 w-full touch-none cursor-crosshair" aria-label="Draw your signature" onPointerDown={start} onPointerMove={move} onPointerUp={stop} onPointerCancel={stop} /></div><div className="flex items-center justify-between gap-3"><p className="text-xs text-slate-500">Iguhit ang pirma mo sa loob ng kahon.</p><button type="button" className="secondary-button px-3 py-2 text-xs" onClick={clear}><Eraser className="h-3.5 w-3.5" />Clear</button></div>{value && <p className="text-xs font-medium text-emerald-700">Pirma captured. Pindutin ang “Sign explanation letter” para i-save.</p>}</div>
}
