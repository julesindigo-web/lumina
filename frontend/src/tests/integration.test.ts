/**
 * Integration Test for LUMINA WebSocket Connections
 *
 * This test verifies that the frontend can connect to the mock WebSocket server
 * and properly handle the three soul connections.
 *
 * Run with: npm test (or npx vitest run)
 */

import { describe, it, expect, beforeAll, afterAll } from 'vitest'
import { WebSocketService } from '../services/websocket'

// Message types from mock server
interface SessionState {
  session_id: string
  is_active: boolean
  souls: {
    presence: { state: string; activity_level: number; current_task: string; last_update: string; metadata: Record<string, unknown> }
    chronicle: { state: string; activity_level: number; current_task: string; last_update: string; metadata: Record<string, unknown> }
    conductor: { state: string; activity_level: number; current_task: string; last_update: string; metadata: Record<string, unknown> }
  }
  conversation_history: Array<{ role: string; content: string }>
  assets_generated: Array<Record<string, unknown>>
}

interface PresenceEvent {
  event_type: string
  timestamp: string
  data: { description: string; confidence: number; source: string }
}

interface ChronicleOutput {
  output_type: 'image' | 'audio'
  data: { id: string; type: string; url: string; thumbnail_url?: string; prompt: string; created_at: string; duration?: number }
}

interface ConductorAction {
  action: string
  target: string
  reason: string
  timestamp: string
  status: string
}

interface CoordinationMessage {
  message: string
  active_souls: string[]
  timestamp: string
}

describe('WebSocket Integration', () => {
  const sessionId = `test-${Date.now()}`
  const baseUrl = 'ws://localhost:8000'
  let wsService: WebSocketService

  beforeAll(() => {
    wsService = new WebSocketService(baseUrl, sessionId)
  })

  afterAll(() => {
    wsService.disconnect()
  })

  it('should connect to PRESENCE WebSocket', async () => {
    await expect(wsService.connect('presence')).resolves.toBeUndefined()
    expect(wsService.isConnected()).toBe(true)
  }, 15000)

  it('should receive initial session state', async () => {
    const messagePromise = new Promise<SessionState>((resolve) => {
      wsService.onMessage('session_state', (data) => {
        resolve(data as SessionState)
      })
    })

    const sessionState = await messagePromise
    expect(sessionState).toHaveProperty('session_id')
    expect(sessionState).toHaveProperty('souls')
    expect(sessionState.souls).toHaveProperty('presence')
    expect(sessionState.souls).toHaveProperty('chronicle')
    expect(sessionState.souls).toHaveProperty('conductor')
  }, 20000)

  it('should receive presence events', async () => {
    const eventPromise = new Promise<PresenceEvent>((resolve) => {
      wsService.onMessage('presence_event', (data) => {
        resolve(data as PresenceEvent)
      })
    })

    // Wait up to 30 seconds for a presence event (mock server sends randomly)
    const event = (await Promise.race([
      eventPromise,
      new Promise<PresenceEvent>((_, reject) => setTimeout(() => reject(new Error('Timeout')), 30000))
    ])) as PresenceEvent

    expect(event).toHaveProperty('event_type')
    expect(event.event_type).toBe('perception')
    expect(event).toHaveProperty('data')
    expect(event.data).toHaveProperty('description')
    expect(event.data).toHaveProperty('confidence')
  })

  it('should receive chronicle outputs', async () => {
    const outputPromise = new Promise<ChronicleOutput>((resolve) => {
      wsService.onMessage('chronicle_output', (data) => {
        resolve(data as ChronicleOutput)
      })
    })

    const output = (await Promise.race([
      outputPromise,
      new Promise<ChronicleOutput>((_, reject) => setTimeout(() => reject(new Error('Timeout')), 30000))
    ])) as ChronicleOutput

    expect(output).toHaveProperty('output_type')
    expect(['image', 'audio']).toContain(output.output_type)
    expect(output).toHaveProperty('data')
    expect(output.data).toHaveProperty('id')
    expect(output.data).toHaveProperty('type')
    expect(output.data).toHaveProperty('url')
  })

  it('should receive conductor actions', async () => {
    const actionPromise = new Promise<ConductorAction>((resolve) => {
      wsService.onMessage('conductor_action', (data) => {
        resolve(data as ConductorAction)
      })
    })

    const action = (await Promise.race([
      actionPromise,
      new Promise<ConductorAction>((_, reject) => setTimeout(() => reject(new Error('Timeout')), 30000))
    ])) as ConductorAction

    expect(action).toHaveProperty('action')
    expect(action).toHaveProperty('target')
    expect(action).toHaveProperty('reason')
    expect(action).toHaveProperty('status')
  })

  it('should receive coordination messages', async () => {
    const coordPromise = new Promise<CoordinationMessage>((resolve) => {
      wsService.onMessage('coordination_message', (data) => {
        resolve(data as CoordinationMessage)
      })
    })

    const message = (await Promise.race([
      coordPromise,
      new Promise<CoordinationMessage>((_, reject) => setTimeout(() => reject(new Error('Timeout')), 30000))
    ])) as CoordinationMessage

    expect(message).toHaveProperty('message')
    expect(message).toHaveProperty('active_souls')
    expect(Array.isArray(message.active_souls)).toBe(true)
  })

  it('should disconnect cleanly', async () => {
    wsService.disconnect()
    expect(wsService.isConnected()).toBe(false)
  })
})
