import { ReactNode, useEffect, useState } from 'react'

// Skip link for keyboard navigation
export function SkipLink() {
  return (
    <a
      href="#main-content"
      className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 z-50 px-4 py-2 bg-soul-presence text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-soul-presence/50"
    >
      Skip to main content
    </a>
  )
}

// Screen reader only utility
export function srOnly(text: string) {
  return (
    <span className="sr-only">{text}</span>
  )
}

// Live region for dynamic content announcements
export function LiveRegion({ children, priority = 'polite' }: { children: ReactNode; priority?: 'polite' | 'assertive' }) {
  return (
    <div
      aria-live={priority}
      aria-atomic="true"
      className="sr-only"
    >
      {children}
    </div>
  )
}

// Hook for reduced motion preference
export function useReducedMotion(): boolean {
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(true) // Default to true for safety
  
  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    
    const updatePreference = () => {
      setPrefersReducedMotion(mediaQuery.matches)
      document.documentElement.classList.toggle('reduce-motion', mediaQuery.matches)
    }
    
    updatePreference()
    mediaQuery.addEventListener('change', updatePreference)
    
    return () => mediaQuery.removeEventListener('change', updatePreference)
  }, [])
  
  return prefersReducedMotion
}

// Focus trap for modals/dialogs
export function useFocusTrap(isActive: boolean, elementRef: React.RefObject<HTMLElement>) {
  useEffect(() => {
    if (!isActive || !elementRef.current) return

    const focusableElements = elementRef.current.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    )
    const firstElement = focusableElements[0] as HTMLElement
    const lastElement = focusableElements[focusableElements.length - 1] as HTMLElement

    const handleTabKey = (e: KeyboardEvent) => {
      if (e.key !== 'Tab') return

      if (e.shiftKey) {
        if (document.activeElement === firstElement) {
          e.preventDefault()
          lastElement?.focus()
        }
      } else {
        if (document.activeElement === lastElement) {
          e.preventDefault()
          firstElement?.focus()
        }
      }
    }

    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        // Close modal or return focus to trigger element
        elementRef.current?.blur()
      }
    }

    // Initial focus
    firstElement?.focus()

    document.addEventListener('keydown', handleTabKey)
    document.addEventListener('keydown', handleEscape)

    return () => {
      document.removeEventListener('keydown', handleTabKey)
      document.removeEventListener('keydown', handleEscape)
    }
  }, [isActive, elementRef])
}

// Announce to screen readers
export function announce(message: string) {
  const announcement = document.getElementById('a11y-announcer')
  if (announcement) {
    announcement.textContent = message
    setTimeout(() => {
      announcement.textContent = ''
    }, 1000)
  }
}

// Create announcer element if it doesn't exist
if (typeof document !== 'undefined') {
  if (!document.getElementById('a11y-announcer')) {
    const announcer = document.createElement('div')
    announcer.id = 'a11y-announcer'
    announcer.setAttribute('aria-live', 'polite')
    announcer.setAttribute('aria-atomic', 'true')
    announcer.className = 'sr-only'
    document.body.appendChild(announcer)
  }
}
