import { ReactNode } from 'react'
import { motion } from 'framer-motion'
import clsx from 'clsx'

interface GlassCardProps {
  children: ReactNode
  title?: string
  subtitle?: string
  className?: string
  onClick?: () => void
  hoverable?: boolean
  soulType?: 'presence' | 'chronicle' | 'conductor'
}

export function GlassCard({
  children,
  title,
  subtitle,
  className,
  onClick,
  hoverable = true,
  soulType,
}: GlassCardProps) {
  const soulGlow = soulType ? `glow-${soulType}` : ''

  return (
    <motion.div
      className={clsx(
        'glass-card',
        soulGlow,
        onClick && 'cursor-pointer',
        className
      )}
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={hoverable ? { scale: 1.02, y: -4 } : undefined}
      onClick={onClick}
      transition={{ duration: 0.2 }}
    >
      {title && (
        <h3 className="text-lg font-semibold mb-2 text-text-primary">{title}</h3>
      )}
      {subtitle && (
        <p className="text-text-secondary text-sm mb-3">{subtitle}</p>
      )}
      {children}
    </motion.div>
  )
}
