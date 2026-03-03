import { useRef, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { useWebRTC } from '../hooks/useWebRTC'
import { GlassPanel } from './GlassPanel'

interface CameraFeedProps {
  stream: MediaStream | null
  onStart: () => Promise<void>
  onStop: () => void
}

export function CameraFeed({ stream, onStart, onStop }: CameraFeedProps) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const { hasCameraPermission } = useWebRTC()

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

  return (
    <GlassPanel title="Camera Feed" className="relative overflow-hidden">
      <div className="relative aspect-video bg-void-dark rounded-xl overflow-hidden">
        {stream ? (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <div className="text-center">
              <div className="text-6xl mb-4">📷</div>
              <p className="text-text-secondary">Camera is off</p>
            </div>
          </div>
        )}

        {/* Permission indicator */}
        <div className="absolute top-3 right-3">
          {hasCameraPermission ? (
            <div className="flex items-center gap-2 bg-green-500/20 border border-green-500/50 rounded-full px-3 py-1">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span className="text-xs text-green-400">Active</span>
            </div>
          ) : (
            <div className="flex items-center gap-2 bg-red-500/20 border border-red-500/50 rounded-full px-3 py-1">
              <div className="w-2 h-2 bg-red-500 rounded-full" />
              <span className="text-xs text-red-400">Off</span>
            </div>
          )}
        </div>

        {/* Controls */}
        <div className="absolute bottom-3 left-1/2 transform -translate-x-1/2 flex gap-2">
          {!stream ? (
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleStartClick}
              className="px-4 py-2 bg-soul-presence/20 border border-soul-presence/50 text-soul-presence rounded-lg text-sm font-medium hover:bg-soul-presence/30 transition-all"
            >
              Start Camera
            </motion.button>
          ) : (
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleStopClick}
              className="px-4 py-2 bg-red-500/20 border border-red-500/50 text-red-400 rounded-lg text-sm font-medium hover:bg-red-500/30 transition-all"
            >
              Stop Camera
            </motion.button>
          )}
        </div>
      </div>

      {/* Description */}
      <p className="text-text-muted text-xs mt-3">
        Real-time camera feed for PRESENCE to observe and interact
      </p>
    </GlassPanel>
  )
}
