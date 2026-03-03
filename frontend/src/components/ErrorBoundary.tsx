import { Component, ErrorInfo, ReactNode } from 'react'
import { GlassPanel } from './GlassPanel'

interface ErrorBoundaryProps {
  children: ReactNode
  fallback?: (error: Error, reset: () => void) => ReactNode
}

interface ErrorBoundaryState {
  hasError: boolean
  error: Error | null
}

/**
 * Error Boundary with Sentient Glass styling
 * Catches React errors and displays user-friendly recovery UI
 */
export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // Log error to console (in production, would send to monitoring)
    console.error('ErrorBoundary caught an error:', error, errorInfo)
  }

  reset = () => {
    this.setState({ hasError: false, error: null })
  }

  render() {
    if (this.state.hasError && this.state.error) {
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.reset)
      }

      return (
        <GlassPanel title="Something went wrong" className="p-6">
          <div className="text-center space-y-4">
            <div className="text-6xl">⚠️</div>
            <div>
              <p className="text-text-primary font-medium mb-2">
                An unexpected error occurred
              </p>
              <p className="text-text-secondary text-sm mb-4">
                {this.state.error.message}
              </p>
            </div>
            <button
              onClick={this.reset}
              className="px-6 py-3 bg-soul-conductor/20 border border-soul-conductor/50 text-soul-conductor rounded-xl hover:bg-soul-conductor/30 transition-all"
            >
              Try Again
            </button>
          </div>
        </GlassPanel>
      )
    }

    return this.props.children
  }
}
