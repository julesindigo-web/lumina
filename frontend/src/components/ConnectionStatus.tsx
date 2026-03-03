import { motion } from 'framer-motion'
import { GlassPanel } from './GlassPanel'
import { useReducedMotion } from './AccessibilityUtils'

import { SoulActivity } from '../stores/soulStore'

interface ConnectionStatusProps {
  souls: {
    presence: SoulActivity
    chronicle: SoulActivity
    conductor: SoulActivity
  }
}

export function ConnectionStatus({ souls }: ConnectionStatusProps) {
  const allConnected = souls.presence.connected && souls.chronicle.connected && souls.conductor.connected
  const shouldReduceMotion = useReducedMotion()

  // For reduced motion, we don't use scale animations
  const statusInitial = shouldReduceMotion ? undefined : { scale: 0.8, opacity: 0 }

  return (
    <GlassPanel title="Connection Status">
      <div
        className="space-y-4"
        role="status"
        aria-live="polite"
        aria-atomic="false"
      >
        {/* Overall Status */}
        <div className="flex items-center justify-between">
          <span className="text-text-secondary text-sm">Overall</span>
          <motion.div
            className={`flex items-center gap-2 px-3 py-1 rounded-full text-xs font-medium ${
              allConnected
                ? 'bg-green-500/20 text-green-400 border border-green-500/30'
                : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'
            }`}
            initial={statusInitial}
            animate={{ scale: 1, opacity: 1 }}
          >
            <div
              className={`w-2 h-2 rounded-full ${
                allConnected ? 'bg-green-400' : 'bg-yellow-400'
              } ${allConnected ? 'animate-pulse' : ''}`}
              aria-hidden="true"
            />
            <span>{allConnected ? 'All Connected' : 'Connecting...'}</span>
          </motion.div>
        </div>

        {/* Individual Soul Status */}
        <div role="list" aria-label="Soul connection status">
          {(['presence', 'chronicle', 'conductor'] as const).map((soul) => {
            const soulData = souls[soul]
            const config = {
              presence: { color: 'soul-presence', label: 'PRESENCE' },
              chronicle: { color: 'soul-chronicle', label: 'CHRONICLE' },
              conductor: { color: 'soul-conductor', label: 'CONDUCTOR' },
            }[soul]

            return (
              <div
                key={soul}
                className="flex items-center justify-between"
                role="listitem"
                aria-label={`${config.label}: ${soulData.connected ? 'connected' : 'disconnected'}, state: ${soulData.state}`}
              >
                <div className="flex items-center gap-2">
                  <div
                    className={`w-3 h-3 rounded-full ${
                      soulData.connected ? 'bg-green-400' : 'bg-red-400'
                    }`}
                    aria-hidden="true"
                  />
                  <span
                    className="text-sm"
                    style={{ color: `var(--${config.color})` }}
                  >
                    {config.label}
                  </span>
                </div>
                <span className="text-xs text-text-muted font-mono">
                  {soulData.state}
                </span>
              </div>
            )
          })}
        </div>

        {/* Activity Levels */}
        <div className="pt-3 border-t border-glass-border">
          <p className="text-text-secondary text-xs mb-2">Activity Levels</p>
          <div role="group" aria-label="Soul activity levels">
            {(['presence', 'chronicle', 'conductor'] as const).map((soul) => {
              const soulData = souls[soul]
              const config = {
                presence: { color: 'soul-presence' },
                chronicle: { color: 'soul-chronicle' },
                conductor: { color: 'soul-conductor' },
              }[soul]

              return (
                <div key={soul} className="mb-2">
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-text-muted">{soul}</span>
                    <span className="text-text-secondary" aria-live="polite">
                      {Math.round(soulData.activity_level * 100)}%
                    </span>
                  </div>
                  <div
                    className="h-1.5 bg-void-light rounded-full overflow-hidden"
                    role="progressbar"
                    aria-valuenow={Math.round(soulData.activity_level * 100)}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-label={`${soul} activity level`}
                  >
                    <motion.div
                      className="h-full rounded-full"
                      style={{ backgroundColor: `var(--${config.color})` }}
                      initial={{ width: 0 }}
                      animate={{ width: `${soulData.activity_level * 100}%` }}
                      transition={{ duration: shouldReduceMotion ? 0 : 0.5 }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </GlassPanel>
  )
}
