import { useRef, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useAudioAnalyzer } from '../hooks/useAudioAnalyzer'
import { GlassPanel } from './GlassPanel'

interface VoiceWaveformProps {
  analyzer: ReturnType<typeof useAudioAnalyzer>['analyzer']
  frequencyData: ReturnType<typeof useAudioAnalyzer>['frequencyData']
  stream: MediaStream | null
  onStart: () => void
}

export function VoiceWaveform({ analyzer, frequencyData, stream, onStart }: VoiceWaveformProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    if (!canvasRef.current || !frequencyData || !analyzer) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Set canvas size
    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = rect.width * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)

    const width = rect.width
    const height = rect.height

    // Clear
    ctx.clearRect(0, 0, width, height)

    // Draw waveform bars
    const barCount = 64
    const barWidth = width / barCount
    const step = Math.floor(frequencyData.length / barCount)

    for (let i = 0; i < barCount; i++) {
      const value = frequencyData[i * step]
      const barHeight = (value / 255) * height

      // Color based on frequency (low to high)
      const hue = 200 + (i / barCount) * 60 // Blue to cyan
      const saturation = 70 + (value / 255) * 30
      const lightness = 40 + (value / 255) * 30

      ctx.fillStyle = `hsl(${hue}, ${saturation}%, ${lightness}%)`

      // Rounded bar
      const x = i * barWidth
      const y = height - barHeight
      const radius = barWidth / 2

      ctx.beginPath()
      ctx.roundRect(x + 2, y, barWidth - 4, barHeight, radius)
      ctx.fill()
    }

    // Draw glow effect
    ctx.shadowBlur = 10
    ctx.shadowColor = 'oklch(0.70 0.15 200)'
  }, [frequencyData, analyzer])

  if (!stream) return null

  return (
    <GlassPanel title="Voice Waveform">
      <div className="relative aspect-video bg-void-dark rounded-xl overflow-hidden">
        <canvas ref={canvasRef} className="w-full h-full" />

        {/* Start overlay if not analyzing */}
        {!analyzer && (
          <div className="absolute inset-0 flex items-center justify-center bg-void/80">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onStart}
              className="px-6 py-3 bg-soul-conductor/20 border border-soul-conductor/50 text-soul-conductor rounded-xl font-medium hover:bg-soul-conductor/30 transition-all"
            >
              Start Audio Analysis
            </motion.button>
          </div>
        )}
      </div>

      <p className="text-text-muted text-xs mt-3">
        Real-time voice frequency visualization for CONDUCTOR
      </p>
    </GlassPanel>
  )
}
