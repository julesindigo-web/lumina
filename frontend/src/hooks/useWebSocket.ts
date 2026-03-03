import { useEffect, useRef, useCallback } from 'react'
import { useSessionStore } from '../stores/sessionStore'
import { useSoulStore } from '../stores/soulStore'
import { getWebSocketService } from '../services/websocket'

const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

export function useWebSocket() {
  const { session } = useSessionStore()
  const { updateSoulActivity, setSoulConnected, setSoulState } = useSoulStore()
  const wsRef = useRef<ReturnType<typeof getWebSocketService> | null>(null)

  const handleMessage = useCallback((type: string) => (data: any) => {
    console.log('WebSocket message:', type, data)

    switch (type) {
      case 'presence_event':
        // Handle PRESENCE soul events
        updateSoulActivity('presence', {
          state: data.event_type || 'ACTIVE',
          current_task: data.scene_description || '',
          activity_level: data.activity_level || 0.5,
        })
        break

      case 'chronicle_output':
        // Handle CHRONICLE soul outputs
        updateSoulActivity('chronicle', {
          state: data.status || 'GENERATING',
          current_task: `Generating ${data.output_type}`,
        })
        break

      case 'conductor_action':
        // Handle CONDUCTOR action plans
        updateSoulActivity('conductor', {
          state: data.status || 'EXECUTING',
          current_task: data.user_command || '',
        })
        break

      case 'coordination_message':
        // Handle inter-soul coordination
        console.log('Coordination:', data)
        break

      default:
        console.warn('Unknown message type:', type)
    }
  }, [updateSoulActivity])

  useEffect(() => {
    if (!session.session_id) return

    // Create WebSocket service for this session
    const service = getWebSocketService(WS_BASE_URL, session.session_id)
    wsRef.current = service

    // Connect to all three soul endpoints
    const connectAll = async () => {
      try {
        await service.connect('presence')
        setSoulConnected('presence', true)
        setSoulState('presence', 'ACTIVE')

        await service.connect('chronicle')
        setSoulConnected('chronicle', true)
        setSoulState('chronicle', 'IDLE')

        await service.connect('conductor')
        setSoulConnected('conductor', true)
        setSoulState('conductor', 'IDLE')

        // Set up message handlers
        service.onMessage('presence_event', handleMessage('presence_event'))
        service.onMessage('chronicle_output', handleMessage('chronicle_output'))
        service.onMessage('conductor_action', handleMessage('conductor_action'))
        service.onMessage('coordination_message', handleMessage('coordination_message'))
      } catch (error) {
        console.error('Failed to connect WebSocket:', error)
      }
    }

    connectAll()

    return () => {
      service.disconnect()
    }
  }, [session.session_id, setSoulConnected, setSoulState, handleMessage])

  const sendMessage = useCallback((soul: 'presence' | 'chronicle' | 'conductor', data: any) => {
    wsRef.current?.send(soul, data)
  }, [])

  const sendBinary = useCallback((soul: 'presence', data: ArrayBuffer) => {
    wsRef.current?.sendBinary(soul, data)
  }, [])

  return {
    sendMessage,
    sendBinary,
    isConnected: wsRef.current?.isConnected() ?? false,
  }
}
