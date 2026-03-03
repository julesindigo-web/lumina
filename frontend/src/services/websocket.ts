export interface WebSocketMessage {
  type: string
  payload: any
  timestamp: string
  session_id: string
  source_soul?: 'presence' | 'chronicle' | 'conductor'
}

export class WebSocketService {
  private ws: WebSocket | null = null
  private url: string
  private sessionId: string
  private messageHandlers: Map<string, (data: any) => void> = new Map()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000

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
      const message: WebSocketMessage = {
        type: data.type || 'message',
        payload: data,
        timestamp: new Date().toISOString(),
        session_id: this.sessionId,
        source_soul: soulType,
      }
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
