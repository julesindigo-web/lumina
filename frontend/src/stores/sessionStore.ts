import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface SoulConnectionState {
  connected: boolean
  state: 'ACTIVE' | 'IDLE' | 'SPEAKING' | 'GENERATING' | 'EXECUTING' | 'ERROR' | 'OFFLINE'
  activity_level: number
  current_task: string
  last_update: string
  metadata: Record<string, any>
}

export interface SessionState {
  session_id: string
  user_id: string
  created_at: string
  updated_at: string
  is_active: boolean
  souls: {
    presence: SoulConnectionState
    chronicle: SoulConnectionState
    conductor: SoulConnectionState
  }
  presence_connected: boolean
  chronicle_connected: boolean
  conductor_connected: boolean
  camera_permission: boolean
  microphone_permission: boolean
  screen_permission: boolean
  conversation_history: Message[]
  assets_generated: AssetReference[]
}

export interface Message {
  message_id: string
  timestamp: string
  role: 'user' | 'presence' | 'chronicle' | 'conductor' | 'system'
  content: string
  metadata?: Record<string, any>
}

export interface AssetReference {
  asset_id: string
  asset_type: 'image' | 'audio' | 'video'
  asset_url: string
  created_at: string
  metadata?: Record<string, any>
}

interface SessionStore {
  session: SessionState
  createSession: () => Promise<void>
  updateSoul: (soul: keyof SessionState['souls'], updates: Partial<SoulConnectionState>) => void
  addMessage: (message: Message) => void
  addAsset: (asset: AssetReference) => void
  setPermission: (type: 'camera' | 'microphone' | 'screen', granted: boolean) => void
  endSession: () => void
}

const generateId = () => {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
}

const now = () => new Date().toISOString()

const initialSoulState: SoulConnectionState = {
  connected: false,
  state: 'OFFLINE',
  activity_level: 0,
  current_task: '',
  last_update: now(),
  metadata: {},
}

const createNewSession = (): SessionState => ({
  session_id: generateId(),
  user_id: 'user-' + generateId(),
  created_at: now(),
  updated_at: now(),
  is_active: true,
  souls: {
    presence: { ...initialSoulState },
    chronicle: { ...initialSoulState },
    conductor: { ...initialSoulState },
  },
  presence_connected: false,
  chronicle_connected: false,
  conductor_connected: false,
  camera_permission: false,
  microphone_permission: false,
  screen_permission: false,
  conversation_history: [],
  assets_generated: [],
})

const initialSessionState = createNewSession()

export const useSessionStore = create<SessionStore>()(
  persist(
    (set) => ({
      session: initialSessionState,
      createSession: async () => {
        // For now, just create a new local session
        // In production, this might call backend API
        set({ session: createNewSession() })
      },
      updateSoul: (soul, updates) =>
        set((state) => ({
          session: {
            ...state.session,
            souls: {
              ...state.session.souls,
              [soul]: {
                ...state.session.souls[soul],
                ...updates,
                last_update: now(),
              },
            },
            updated_at: now(),
          },
        })),
      addMessage: (message) =>
        set((state) => ({
          session: {
            ...state.session,
            conversation_history: [...state.session.conversation_history, message],
            updated_at: now(),
          },
        })),
      addAsset: (asset) =>
        set((state) => ({
          session: {
            ...state.session,
            assets_generated: [...state.session.assets_generated, asset],
            updated_at: now(),
          },
        })),
      setPermission: (type, granted) =>
        set((state) => ({
          session: {
            ...state.session,
            [`${type}_permission`]: granted,
            updated_at: now(),
          },
        })),
      endSession: () =>
        set((state) => ({
          session: {
            ...state.session,
            is_active: false,
            updated_at: now(),
          },
        })),
    }),
    {
      name: 'lumina-session',
      partialize: (state) => ({
        session: {
          session_id: state.session.session_id,
          user_id: state.session.user_id,
          created_at: state.session.created_at,
          conversation_history: state.session.conversation_history,
          assets_generated: state.session.assets_generated,
        },
      }),
    }
  )
)
