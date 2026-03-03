import { useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAudioAnalyzer } from '../hooks/useAudioAnalyzer'
import { GlassPanel } from './GlassPanel'
import { useReducedMotion } from './AccessibilityUtils'

interface VoiceWaveformProps {
  analyzer: ReturnType<typeof useAudioAnalyzer>['analyzer']
  frequencyData: ReturnType<typeof useAudioAnalyzer>['frequencyData']
  stream: MediaStream | null
  onStart: () => void
}

export function VoiceWaveform({ analyzer, frequencyData, stream, onStart }: VoiceWaveformProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const shouldReduceMotion = useReducedMotion()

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

    const draw = () => {
      if (!shouldReduceMotion) {
        requestAnimationFrame(draw)
      }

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
    }

    draw()
  }, [frequencyData, analyzer, shouldReduceMotion])

  // For reduced motion, we don't use hover/tap animations
  const buttonHoverProps = shouldReduceMotion ? {} : { whileHover: { scale: 1.05 } }
  const buttonTapProps = shouldReduceMotion ? {} : { whileTap: { scale: 0.95 } }

  return (
    <GlassPanel title="Voice Waveform">
      <div className="relative aspect-video bg-void-dark rounded-xl overflow-hidden">
        <canvas
          ref={canvasRef}
          className="w-full h-full"
          aria-label="Voice frequency visualization showing audio spectrum in real-time"
          role="img"
        />

        <AnimatePresence mode="wait">
          {!analyzer && (
            <motion.div
              key="audio-inactive"
              className="absolute inset-0 flex items-center justify-center bg-void/80"
              initial={shouldReduceMotion ? undefined : { opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={shouldReduceMotion ? undefined : { opacity: 0 }}
              transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
            >
              <div className="text-center p-6">
                <p className="text-text-secondary text-lg mb-2">
                  Audio analysis inactive
                </p>
                <p className="text-text-muted text-sm">
                  Click below to enable voice input
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="absolute bottom-4 left-4 right-4 flex justify-center">
          <AnimatePresence mode="wait">
            {!analyzer && (
              <motion.button
                key="start-btn"
                {...buttonHoverProps}
                {...buttonTapProps}
                initial={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                onClick={onStart}
                className="px-6 py-3 bg-soul-conductor/20 border border-soul-conductor/50 text-soul-conductor rounded-xl font-medium hover:bg-soul-conductor/30 transition-all min-h-[44px] min-w-[44px]"
                aria-label="Start audio analysis"
              >
                Start Audio Analysis
              </motion.button>
            )}
          </AnimatePresence>
        </div>
      </div>

      {/* Screen reader only status */}
      <div className="sr-only" aria-live="polite" aria-atomic="true">
        Voice waveform: {stream ? 'active' : 'inactive'}.
        {analyzer ? ' Audio analysis is running.' : ' Audio analysis is not running.'}
      </div>

      {/* Description */}
      <p className="text-text-muted text-xs mt-3">
        Real-time voice frequency visualization for CONDUCTOR to understand speech patterns
      </p>
    </GlassPanel>
  )
}
