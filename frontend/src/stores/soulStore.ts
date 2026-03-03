import { create } from 'zustand'

export type SoulType = 'presence' | 'chronicle' | 'conductor'

export type SoulState =
  | 'ACTIVE'
  | 'IDLE'
  | 'SPEAKING'
  | 'GENERATING'
  | 'EXECUTING'
  | 'ERROR'
  | 'OFFLINE'

export interface SoulActivity {
  connected: boolean
  state: SoulState
  activity_level: number // 0-1
  current_task: string
  last_update: string
  metadata: Record<string, any>
}

interface SoulStore {
  souls: {
    presence: SoulActivity
    chronicle: SoulActivity
    conductor: SoulActivity
  }
  initializeSouls: () => void
  updateSoulActivity: (
    soul: SoulType,
    updates: Partial<Omit<SoulActivity, 'last_update'>>
  ) => void
  setSoulConnected: (soul: SoulType, connected: boolean) => void
  setSoulState: (soul: SoulType, state: SoulState) => void
  setSoulTask: (soul: SoulType, task: string) => void
  setActivityLevel: (soul: SoulType, level: number) => void
  getActiveSouls: () => SoulType[]
  getSoulColor: (soul: SoulType) => string
}

const initialSoulActivity: SoulActivity = {
  connected: false,
  state: 'OFFLINE',
  activity_level: 0,
  current_task: '',
  last_update: new Date().toISOString(),
  metadata: {},
}

const initialState = {
  presence: { ...initialSoulActivity },
  chronicle: { ...initialSoulActivity },
  conductor: { ...initialSoulActivity },
}

export const useSoulStore = create<SoulStore>((set, get) => ({
  souls: initialState,

  initializeSouls: () =>
    set(() => ({
      souls: initialState,
    })),

  updateSoulActivity: (soul, updates) =>
    set((state) => ({
      souls: {
        ...state.souls,
        [soul]: {
          ...state.souls[soul],
          ...updates,
          last_update: new Date().toISOString(),
        },
      },
    })),

  setSoulConnected: (soul, connected) =>
    set((state) => ({
      souls: {
        ...state.souls,
        [soul]: {
          ...state.souls[soul],
          connected,
          last_update: new Date().toISOString(),
        },
      },
    })),

  setSoulState: (soul, newState) =>
    set((state) => ({
      souls: {
        ...state.souls,
        [soul]: {
          ...state.souls[soul],
          state: newState,
          last_update: new Date().toISOString(),
        },
      },
    })),

  setSoulTask: (soul, task) =>
    set((state) => ({
      souls: {
        ...state.souls,
        [soul]: {
          ...state.souls[soul],
          current_task: task,
          last_update: new Date().toISOString(),
        },
      },
    })),

  setActivityLevel: (soul, level) =>
    set((state) => ({
      souls: {
        ...state.souls,
        [soul]: {
          ...state.souls[soul],
          activity_level: Math.max(0, Math.min(1, level)),
          last_update: new Date().toISOString(),
        },
      },
    })),

  getActiveSouls: () => {
    const state = get()
    return (Object.keys(state.souls) as SoulType[]).filter(
      (key) => state.souls[key].connected && state.souls[key].state !== 'OFFLINE'
    )
  },

  getSoulColor: (soul) => {
    const colors = {
      presence: 'oklch(0.75 0.18 35)',
      chronicle: 'oklch(0.65 0.22 310)',
      conductor: 'oklch(0.70 0.15 200)',
    }
    return colors[soul]
  },
}))
