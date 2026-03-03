import { useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useSessionStore } from '../stores/sessionStore'
import { GlassPanel } from './GlassPanel'

export function MessageLog() {
  const { session } = useSessionStore()
  const messagesEndRef = useRef<HTMLDivElement>(null)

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

  return (
    <GlassPanel title="Conversation Log">
      <div className="h-64 overflow-y-auto space-y-3 pr-2">
        <AnimatePresence>
          {session.conversation_history.map((message) => (
            <motion.div
              key={message.message_id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.3 }}
              className={`p-3 rounded-lg border ${getMessageStyle(message.role)}`}
            >
              <div className="flex items-center gap-2 mb-1">
                <span className={`text-xs font-mono uppercase ${getSoulColor(message.role)}`}>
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
        <div ref={messagesEndRef} />
      </div>

      {session.conversation_history.length === 0 && (
        <div className="text-center py-8 text-text-muted">
          <p className="text-lg mb-2">No messages yet</p>
          <p className="text-sm">Start the conversation to see messages appear here</p>
        </div>
      )}
    </GlassPanel>
  )
}
