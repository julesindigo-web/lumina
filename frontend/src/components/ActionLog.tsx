import { motion, AnimatePresence } from 'framer-motion'
import { GlassPanel } from './GlassPanel'
import { useReducedMotion } from './AccessibilityUtils'

interface ActionLogProps {
  actions: any[] // TODO: define proper Action type
}

export function ActionLog({ actions }: ActionLogProps) {
  // Mock data for now - will be replaced with real actions from store
  const mockActions = [
    { id: '1', type: 'navigate', description: 'Navigate to Settings', status: 'completed', timestamp: new Date().toISOString() },
    { id: '2', type: 'click', description: 'Click "Submit" button', status: 'pending', timestamp: new Date().toISOString() },
  ]

  const displayActions = actions.length > 0 ? actions : mockActions
  const shouldReduceMotion = useReducedMotion()

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-500/20 text-green-400 border-green-500/30'
      case 'pending':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30'
      case 'failed':
        return 'bg-red-500/20 text-red-400 border-red-500/30'
      default:
        return 'bg-surface/20 text-text-secondary border-surface/30'
    }
  }

  const getActionIcon = (type: string) => {
    switch (type) {
      case 'navigate':
        return '🧭'
      case 'click':
        return '👆'
      case 'type':
        return '⌨️'
      case 'scroll':
        return '📜'
      default:
        return '⚡'
    }
  }

  return (
    <GlassPanel title="Action Log">
      <div
        className="space-y-3"
        role="list"
        aria-label="CONDUCTOR action log"
        aria-live="polite"
      >
        {displayActions.length === 0 ? (
          <p className="text-text-muted text-center py-4" role="status">
            No actions yet
          </p>
        ) : (
          <div className="space-y-2">
            <AnimatePresence mode="wait">
              {displayActions.map((action, index) => (
                <motion.div
                  key={action.id}
                  initial={shouldReduceMotion ? undefined : { opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={shouldReduceMotion ? undefined : { opacity: 0, x: 10 }}
                  transition={{ delay: shouldReduceMotion ? 0 : index * 0.1 }}
                  className={`p-3 rounded-lg border ${getStatusColor(action.status)}`}
                  role="listitem"
                  aria-label={`Action: ${action.description}, type: ${action.type}, status: ${action.status}`}
                >
                  <div className="flex items-center gap-2">
                    <span className="text-lg" aria-hidden="true">
                      {getActionIcon(action.type)}
                    </span>
                    <div className="flex-1">
                      <p className="text-sm font-medium">{action.description}</p>
                      <p className="text-xs opacity-70">
                        {new Date(action.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                    <span
                      className={`text-xs px-2 py-1 rounded-full border ${getStatusColor(action.status)}`}
                      aria-hidden="true"
                    >
                      {action.status}
                    </span>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
      </div>

      {/* Screen reader only summary */}
      <div className="sr-only" aria-live="polite" aria-atomic="true">
        {displayActions.length} action{displayActions.length !== 1 ? 's' : ''} in log.
        {displayActions.filter(a => a.status === 'completed').length} completed.
        {displayActions.filter(a => a.status === 'pending').length} pending.
        {displayActions.filter(a => a.status === 'failed').length} failed.
      </div>
    </GlassPanel>
  )
}
