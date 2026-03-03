import { ReactNode } from 'react'
import clsx from 'clsx'

interface GlassPanelProps {
  children: ReactNode
  title?: string
  className?: string
  heavy?: boolean
}

export function GlassPanel({ children, title, className, heavy = false }: GlassPanelProps) {
  return (
    <div
      className={clsx(
        heavy ? 'glass-heavy' : 'glass',
        'rounded-2xl p-6',
        className
      )}
    >
      {title && (
        <h2 className="text-xl font-semibold mb-4 text-text-primary">{title}</h2>
      )}
      {children}
    </div>
  )
}
