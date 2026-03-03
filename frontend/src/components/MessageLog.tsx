import { useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useSessionStore } from '../stores/sessionStore'
import { GlassPanel } from './GlassPanel'
import { useReducedMotion } from './AccessibilityUtils'

export function MessageLog() {
  const { session } = useSessionStore()
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const shouldReduceMotion = useReducedMotion()

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [session.conversation_history])

  const getMessageStyle = (role: string) => {
    switch (role) {
      case 'user':
        return 'bg-soul-conductor/20 border-soul-conductor/30 ml-8'
      case 'presence':
        return 'bg-soul-presence/20 border-soul-presence/30 mr-8'
      case 'chronicle':
        return 'bg-soul-chronicle/20 border-soul-chronicle/30 ml-8'
      case 'conductor':
        return 'bg-soul-conductor/20 border-soul-conductor/30 mr-8'
      default:
        return 'bg-surface/20 border-surface/30'
    }
  }

  const getSoulColor = (role: string) => {
    switch (role) {
      case 'presence':
        return 'text-soul-presence'
      case 'chronicle':
        return 'text-soul-chronicle'
      case 'conductor':
        return 'text-soul-conductor'
      default:
        return 'text-text-secondary'
    }
  }

  // For reduced motion, we don't use enter/exit animations
  const messageInitial = shouldReduceMotion ? undefined : { opacity: 0, y: 10 }
  const messageExit = shouldReduceMotion ? undefined : { opacity: 0, y: -10 }

  return (
    <GlassPanel title="Conversation Log">
      <div
        className="h-64 overflow-y-auto space-y-3 pr-2"
        role="log"
        aria-live="polite"
        aria-atomic="false"
      >
        <AnimatePresence mode="wait">
          {session.conversation_history.map((message) => (
            <motion.div
              key={message.message_id}
              initial={messageInitial}
              animate={{ opacity: 1, y: 0 }}
              exit={messageExit}
              transition={{ duration: shouldReduceMotion ? 0 : 0.3 }}
              className={`p-3 rounded-lg border ${getMessageStyle(message.role)}`}
              role="article"
              aria-label={`Message from ${message.role}`}
            >
              <div className="flex items-center gap-2 mb-1">
                <span
                  className={`text-xs font-mono uppercase ${getSoulColor(message.role)}`}
                  aria-hidden="true"
                >
                  {message.role}
                </span>
                <span className="text-xs text-text-muted">
                  {new Date(message.timestamp).toLocaleTimeString()}
                </span>
              </div>
              <p className="text-sm text-text-primary">{message.content}</p>
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={messagesEndRef} aria-hidden="true" />
      </div>

      {session.conversation_history.length === 0 && (
        <div className="text-center py-8 text-text-muted" role="status" aria-live="polite">
          <p className="text-lg mb-2">No messages yet</p>
          <p className="text-sm">Start the conversation to see messages appear here</p>
        </div>
      )}

      {/* Screen reader only message count */}
      <div className="sr-only" aria-live="polite" aria-atomic="true">
        {session.conversation_history.length} message
        {session.conversation_history.length !== 1 ? 's' : ''} in conversation log
      </div>
    </GlassPanel>
  )
}
