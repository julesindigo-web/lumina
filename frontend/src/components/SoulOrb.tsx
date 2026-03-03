import { motion } from 'framer-motion'
import { SoulType, SoulState } from '../stores/soulStore'

interface SoulOrbProps {
  soulType: SoulType
  activity: number
  state: SoulState
  currentTask: string
}

const soulConfig = {
  presence: {
    color: 'oklch(0.75 0.18 35)',
    lightColor: 'oklch(0.85 0.15 25)',
    gradient: 'text-gradient-presence',
    glow: 'glow-presence',
    label: 'PRESENCE',
    icon: '👁️',
  },
  chronicle: {
    color: 'oklch(0.65 0.22 310)',
    lightColor: 'oklch(0.80 0.18 330)',
    gradient: 'text-gradient-chronicle',
    glow: 'glow-chronicle',
    label: 'CHRONICLE',
    icon: '📜',
  },
  conductor: {
    color: 'oklch(0.70 0.15 200)',
    lightColor: 'oklch(0.85 0.12 220)',
    gradient: 'text-gradient-conductor',
    glow: 'glow-conductor',
    label: 'CONDUCTOR',
    icon: '🎯',
  },
}

const stateColors: Record<SoulState, string> = {
  ACTIVE: 'text-green-400',
  IDLE: 'text-yellow-400',
  SPEAKING: 'text-blue-400',
  GENERATING: 'text-purple-400',
  EXECUTING: 'text-cyan-400',
  ERROR: 'text-red-400',
  OFFLINE: 'text-gray-500',
}

export function SoulOrb({ soulType, activity, state, currentTask }: SoulOrbProps) {
  const config = soulConfig[soulType]

  return (
    <motion.div
      className="glass-card flex flex-col items-center justify-center p-6"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      whileHover={{ scale: 1.02 }}
      role="img"
      aria-label={`${config.label} soul orb: ${state} state, activity level ${Math.round(activity * 100)}%, current task: ${currentTask || 'idle'}`}
    >
      {/* Orb */}
      <div className="relative mb-4">
        <motion.div
          className={`w-24 h-24 rounded-full flex items-center justify-center text-4xl ${config.glow}`}
          style={{
            background: `radial-gradient(circle at 30% 30%, ${config.lightColor}, ${config.color})`,
            boxShadow: `0 0 30px ${config.color}, 0 0 60px ${config.color}`,
          }}
          aria-hidden="true"
          animate={{
            scale: [1, 1 + activity * 0.1, 1],
            boxShadow: [
              `0 0 20px ${config.color}, 0 0 40px ${config.color}`,
              `0 0 40px ${config.color}, 0 0 80px ${config.color}`,
              `0 0 20px ${config.color}, 0 0 40px ${config.color}`,
            ],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        >
          {config.icon}
        </motion.div>

        {/* Activity ring */}
        <svg
          className="absolute inset-0 w-24 h-24 transform -rotate-90"
          viewBox="0 0 100 100"
        >
          <circle
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke="rgba(255,255,255,0.1)"
            strokeWidth="4"
          />
          <motion.circle
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke={config.color}
            strokeWidth="4"
            strokeDasharray={`${activity * 283} 283`}
            strokeLinecap="round"
            initial={{ pathLength: 0 }}
            animate={{ pathLength: activity }}
            transition={{ duration: 0.5 }}
          />
        </svg>
      </div>

      {/* Label */}
      <h3 className={`text-lg font-bold mb-1 ${config.gradient}`} id={`${soulType}-label`}>{config.label}</h3>

      {/* State */}
      <div
        className={`text-sm font-mono mb-2 ${stateColors[state]}`}
        aria-live="polite"
        aria-atomic="true"
      >
        {state}
      </div>

      {/* Current Task */}
      <p className="text-text-secondary text-xs text-center line-clamp-2" aria-describedby={`${soulType}-label`}>
        {currentTask || 'Idle'}
      </p>

      {/* Activity Bar */}
      <div className="w-full mt-4 bg-void-light rounded-full h-2 overflow-hidden">
        <motion.div
          className="h-full rounded-full"
          style={{ backgroundColor: config.color }}
          initial={{ width: 0 }}
          animate={{ width: `${activity * 100}%` }}
          transition={{ duration: 0.3 }}
        />
      </div>
    </motion.div>
  )
}
