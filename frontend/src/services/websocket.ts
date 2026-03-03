export interface WebSocketMessage {
  type: string
  payload: any
  timestamp: string
  session_id: string
  source_soul?: 'presence' | 'chronicle' | 'conductor'
  message_id?: string
}

export class WebSocketService {
  private ws: WebSocket | null = null
  private url: string
  private sessionId: string
  private messageHandlers: Map<string, (data: any) => void> = new Map()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private messageTimestamps: Map<string, number> = new Map()
  private latencySamples: number[] = []
  private readonly maxLatencySamples = 100

  constructor(baseUrl: string, sessionId: string) {
    this.url = baseUrl
    this.sessionId = sessionId
  }

  connect(soulType: 'presence' | 'chronicle' | 'conductor'): Promise<void> {
    return new Promise((resolve, reject) => {
      const wsUrl = `${this.url}/ws/${soulType}/${this.sessionId}`
      this.ws = new WebSocket(wsUrl)

      this.ws.onopen = () => {
        console.log(`WebSocket connected: ${soulType}`)
        this.reconnectAttempts = 0
        resolve()
      }

      this.ws.onclose = (event) => {
        console.log(`WebSocket closed: ${soulType}`, event)
        this.attemptReconnect(soulType)
      }

      this.ws.onerror = (error) => {
        console.error(`WebSocket error: ${soulType}`, error)
        reject(error)
      }

      this.ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data)
          this.routeMessage(message)
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
        }
      }
    })
  }

  private routeMessage(message: WebSocketMessage) {
    const handler = this.messageHandlers.get(message.type)
    if (handler) {
      handler(message.payload)
    } else {
      console.warn(`No handler for message type: ${message.type}`)
    }
  }

  onMessage(type: string, handler: (data: any) => void): () => void {
    this.messageHandlers.set(type, handler)
    return () => this.messageHandlers.delete(type)
  }

  send(soulType: 'presence' | 'chronicle' | 'conductor', data: any): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      const messageId = `${soulType}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
      const message: WebSocketMessage = {
        type: data.type || 'message',
        payload: data,
        timestamp: new Date().toISOString(),
        session_id: this.sessionId,
        source_soul: soulType,
        message_id: messageId,
      }
      this.recordMessageSent(messageId)
      this.ws.send(JSON.stringify(message))
    } else {
      console.error('WebSocket not connected')
    }
  }

  sendBinary(_soulType: 'presence' | 'chronicle' | 'conductor', data: ArrayBuffer): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(data)
    } else {
      console.error('WebSocket not connected')
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close(1000, 'Normal closure')
      this.ws = null
    }
  }

  private attemptReconnect(soulType: 'presence' | 'chronicle' | 'conductor'): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1)
      console.log(`Attempting reconnect ${this.reconnectAttempts}/${this.maxReconnectAttempts} in ${delay}ms`)

      setTimeout(() => {
        this.connect(soulType).catch((error) => {
          console.error('Reconnect failed:', error)
        })
      }, delay)
    } else {
      console.error('Max reconnect attempts reached')
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }

  // Performance monitoring
  recordMessageSent(messageId: string): void {
    this.messageTimestamps.set(messageId, Date.now())
  }

  recordMessageReceived(messageId: string): void {
    const sentTime = this.messageTimestamps.get(messageId)
    if (sentTime) {
      const latency = Date.now() - sentTime
      this.latencySamples.push(latency)
      if (this.latencySamples.length > this.maxLatencySamples) {
        this.latencySamples.shift()
      }
      this.messageTimestamps.delete(messageId)
    }
  }

  getLatencyStats(): { avg: number; p95: number; max: number } | null {
    if (this.latencySamples.length === 0) return null
    const sorted = [...this.latencySamples].sort((a, b) => a - b)
    const avg = sorted.reduce((a, b) => a + b, 0) / sorted.length
    const p95Index = Math.floor(sorted.length * 0.95)
    const p95 = sorted[p95Index]
    const max = sorted[sorted.length - 1]
    return { avg, p95, max }
  }

  getConnectionQuality(): 'excellent' | 'good' | 'fair' | 'poor' | 'unknown' {
    const stats = this.getLatencyStats()
    if (!stats) return 'unknown'
    if (stats.p95 < 100) return 'excellent'
    if (stats.p95 < 250) return 'good'
    if (stats.p95 < 500) return 'fair'
    return 'poor'
  }
}

// Singleton instance per session
const wsInstances = new Map<string, WebSocketService>()

export function getWebSocketService(baseUrl: string, sessionId: string): WebSocketService {
  if (!wsInstances.has(sessionId)) {
    wsInstances.set(sessionId, new WebSocketService(baseUrl, sessionId))
  }
  return wsInstances.get(sessionId)!
}

export function disconnectWebSocket(sessionId: string): void {
  const service = wsInstances.get(sessionId)
  if (service) {
    service.disconnect()
    wsInstances.delete(sessionId)
  }
}
