import { motion, AnimatePresence } from 'framer-motion'
import { useEffect, useState } from 'react'

export type ToastType = 'success' | 'error' | 'warning' | 'info'

export interface Toast {
  id: string
  type: ToastType
  title: string
  message?: string
  duration?: number // ms, default 5000
}

// Global toast state (simplified for MVP - in production would use context)
let toastAddCallback: ((toast: Omit<Toast, 'id'>) => void) | null = null
let toastRemoveCallback: ((id: string) => void) | null = null

export const toast = {
  success: (title: string, message?: string) =>
    toastAddCallback?.({ type: 'success', title, message }),
  error: (title: string, message?: string) =>
    toastAddCallback?.({ type: 'error', title, message }),
  warning: (title: string, message?: string) =>
    toastAddCallback?.({ type: 'warning', title, message }),
  info: (title: string, message?: string) =>
    toastAddCallback?.({ type: 'info', title, message }),
}

export function ToastContainer() {
  const [toasts, setToasts] = useState<Toast[]>([])

  useEffect(() => {
    toastAddCallback = (toast) => {
      const id = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
      const newToast: Toast = { ...toast, id, duration: toast.duration || 5000 }
      setToasts((prev) => [...prev, newToast])

      // Auto-remove after duration
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id))
      }, newToast.duration)
    }

    toastRemoveCallback = (id) => {
      setToasts((prev) => prev.filter((t) => t.id !== id))
    }

    return () => {
      toastAddCallback = null
      toastRemoveCallback = null
    }
  }, [])

  const getToastStyles = (type: ToastType) => {
    switch (type) {
      case 'success':
        return 'bg-green-500/20 border-green-500/50 text-green-400'
      case 'error':
        return 'bg-red-500/20 border-red-500/50 text-red-400'
      case 'warning':
        return 'bg-yellow-500/20 border-yellow-500/50 text-yellow-400'
      case 'info':
        return 'bg-soul-conductor/20 border-soul-conductor/50 text-soul-conductor'
    }
  }

  const getIcon = (type: ToastType) => {
    switch (type) {
      case 'success':
        return '✓'
      case 'error':
        return '✕'
      case 'warning':
        return '⚠'
      case 'info':
        return 'ℹ'
    }
  }

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2 max-w-sm w-full">
      <AnimatePresence>
        {toasts.map((toast) => (
          <motion.div
            key={toast.id}
            initial={{ opacity: 0, x: 100, scale: 0.8 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: 100, scale: 0.8 }}
            className={`p-4 rounded-xl border backdrop-blur-md ${getToastStyles(toast.type)}`}
          >
            <div className="flex items-start gap-3">
              <span className="text-xl">{getIcon(toast.type)}</span>
              <div className="flex-1 min-w-0">
                <p className="font-medium mb-1">{toast.title}</p>
                {toast.message && (
                  <p className="text-sm opacity-80 break-words">{toast.message}</p>
                )}
              </div>
              <button
                onClick={() => toastRemoveCallback?.(toast.id)}
                className="opacity-70 hover:opacity-100 text-lg leading-none"
              >
                ×
              </button>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}
