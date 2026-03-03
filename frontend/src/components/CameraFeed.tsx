import { useRef, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useWebRTC } from '../hooks/useWebRTC'
import { GlassPanel } from './GlassPanel'
import { useReducedMotion } from './AccessibilityUtils'

interface CameraFeedProps {
  stream: MediaStream | null
  onStart: () => Promise<void>
  onStop: () => void
}

export function CameraFeed({ stream, onStart, onStop }: CameraFeedProps) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const { hasCameraPermission } = useWebRTC()
  const shouldReduceMotion = useReducedMotion()

  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream
    }
  }, [stream])

  const handleStartClick = useCallback(async () => {
    await onStart()
  }, [onStart])

  const handleStopClick = useCallback(() => {
    onStop()
  }, [onStop])

  // For reduced motion, we don't use hover/tap animations - use conditional spread

  return (
    <GlassPanel title="Camera Feed" className="relative overflow-hidden">
      <div className="relative aspect-video bg-void-dark rounded-xl overflow-hidden">
        <AnimatePresence mode="wait">
          {stream ? (
            <motion.video
              key="camera-active"
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
              aria-label="Live camera feed showing your face"
              aria-live="polite"
              initial={shouldReduceMotion ? undefined : { opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={shouldReduceMotion ? undefined : { opacity: 0 }}
              transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
            />
          ) : (
            <motion.div
              key="camera-inactive"
              className="w-full h-full flex items-center justify-center bg-void-dark"
              initial={shouldReduceMotion ? undefined : { opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={shouldReduceMotion ? undefined : { opacity: 0 }}
              transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
            >
              <div className="text-center">
                <div className="text-6xl mb-4" aria-hidden="true">📷</div>
                <p className="text-text-secondary">Camera is off</p>
                <p className="text-text-muted text-sm mt-2">
                  Click the button below to enable camera access
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Permission indicator */}
        <div className="absolute top-3 right-3" role="status" aria-live="polite">
          {hasCameraPermission ? (
            <div className="flex items-center gap-2 bg-green-500/20 border border-green-500/50 rounded-full px-3 py-1">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" aria-hidden="true" />
              <span className="text-xs text-green-400">Active</span>
            </div>
          ) : (
            <div className="flex items-center gap-2 bg-red-500/20 border border-red-500/50 rounded-full px-3 py-1">
              <div className="w-2 h-2 bg-red-500 rounded-full" aria-hidden="true" />
              <span className="text-xs text-red-400">Off</span>
            </div>
          )}
        </div>

        {/* Controls */}
        <div className="absolute bottom-3 left-1/2 transform -translate-x-1/2 flex gap-2">
          <AnimatePresence mode="wait">
            {!stream ? (
              <motion.button
                  key="start-btn"
                  initial={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                  whileHover={shouldReduceMotion ? undefined : { scale: 1.05 }}
                  whileTap={shouldReduceMotion ? undefined : { scale: 0.95 }}
                onClick={handleStartClick}
                className="px-4 py-2 bg-soul-presence/20 border border-soul-presence/50 text-soul-presence rounded-lg text-sm font-medium hover:bg-soul-presence/30 transition-all min-h-[44px] min-w-[44px]"
                aria-label="Start camera feed"
              >
                Start Camera
              </motion.button>
            ) : (
              <motion.button
                key="stop-btn"
                initial={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.9 }}
                whileHover={shouldReduceMotion ? undefined : { scale: 1.05 }}
                whileTap={shouldReduceMotion ? undefined : { scale: 0.95 }}
                onClick={handleStopClick}
                className="px-4 py-2 bg-red-500/20 border border-red-500/50 text-red-400 rounded-lg text-sm font-medium hover:bg-red-500/30 transition-all min-h-[44px] min-w-[44px]"
                aria-label="Stop camera feed"
              >
                Stop Camera
              </motion.button>
            )}
          </AnimatePresence>
        </div>
      </div>

      {/* Screen reader only status */}
      <div className="sr-only" aria-live="polite" aria-atomic="true">
        Camera feed: {stream ? 'active' : 'inactive'}.
        {hasCameraPermission ? 'Camera permission granted.' : 'Camera permission not granted.'}
      </div>

      {/* Description */}
      <p className="text-text-muted text-xs mt-3">
        Real-time camera feed for PRESENCE to observe and interact
      </p>
    </GlassPanel>
  )
}
