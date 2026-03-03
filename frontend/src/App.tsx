import { useEffect } from 'react'
import { useSoulStore } from './stores/soulStore'
import { useSessionStore } from './stores/sessionStore'
import { AuroraBackground } from './components/AuroraBackground'
import { SoulOrb } from './components/SoulOrb'
import { GlassPanel } from './components/GlassPanel'
import { CameraFeed } from './components/CameraFeed'
import { VoiceWaveform } from './components/VoiceWaveform'
import { MessageLog } from './components/MessageLog'
import { ActionLog } from './components/ActionLog'
import { ConnectionStatus } from './components/ConnectionStatus'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ToastContainer } from './components/ToastContainer'
import { SkipLink } from './components/AccessibilityUtils'
import { useWebSocket } from './hooks/useWebSocket'
import { useWebRTC } from './hooks/useWebRTC'
import { useAudioAnalyzer } from './hooks/useAudioAnalyzer'
import { AssetReference } from './stores/sessionStore'

function App() {
  const { souls, initializeSouls } = useSoulStore()
  const { session, createSession } = useSessionStore()

  // Initialize WebSocket connections
  useWebSocket()

  // Initialize WebRTC (camera + screen capture)
  const { cameraStream, startCamera, stopCamera, startScreenShare, audioStream } =
    useWebRTC()

  // Initialize audio analyzer for voice waveform
  const { analyzer, frequencyData, startAnalysis } = useAudioAnalyzer(audioStream)

  useEffect(() => {
    const init = async () => {
      await createSession()
      initializeSouls()
    }
    init()
  }, [createSession, initializeSouls])

  return (
    <ErrorBoundary>
      <div className="min-h-screen relative overflow-hidden">
        {/* Skip link for keyboard navigation */}
        <SkipLink />
        {/* Aurora Background */}
        <AuroraBackground activity={{
          presence: souls.presence.activity_level,
          chronicle: souls.chronicle.activity_level,
          conductor: souls.conductor.activity_level,
        }} />

        {/* Main Content */}
        <main id="main-content" className="relative z-10 container mx-auto px-4 py-4 md:py-8">
        {/* Header */}
        <header className="mb-4 md:mb-8" role="banner">
          <GlassPanel className="text-center py-4 md:py-6">
            <h1 className="text-2xl md:text-4xl font-bold mb-1 md:mb-2 tracking-tight">
              <span className="text-gradient-presence">LUMINA</span>
            </h1>
            <p className="text-text-secondary text-xs md:text-sm">
              Sovereign Multi-Soul AI Agent System
            </p>
          </GlassPanel>
        </header>

        {/* Soul Activity Orbs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 md:gap-6 mb-4 md:mb-8">
          <SoulOrb
            soulType="presence"
            activity={souls.presence.activity_level}
            state={souls.presence.state}
            currentTask={souls.presence.current_task}
          />
          <SoulOrb
            soulType="chronicle"
            activity={souls.chronicle.activity_level}
            state={souls.chronicle.state}
            currentTask={souls.chronicle.current_task}
          />
          <SoulOrb
            soulType="conductor"
            activity={souls.conductor.activity_level}
            state={souls.conductor.state}
            currentTask={souls.conductor.current_task}
          />
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-3 md:gap-6">
          {/* Left Column: Camera & Voice */}
          <div className="lg:col-span-2 space-y-4 md:space-y-6">
            <CameraFeed
              stream={cameraStream}
              onStart={startCamera}
              onStop={stopCamera}
            />

            {audioStream && (
              <VoiceWaveform
                analyzer={analyzer}
                frequencyData={frequencyData}
                stream={audioStream}
                onStart={startAnalysis}
              />
            )}

            <MessageLog />
          </div>

          {/* Right Column: Controls & Actions */}
          <div className="space-y-6">
            <ConnectionStatus souls={souls} />

            <GlassPanel title="Soul Controls" className="sticky top-4">
              <div className="space-y-3 md:space-y-4" role="group" aria-label="Soul control buttons">
                <button
                  onClick={startCamera}
                  disabled={!!cameraStream}
                  className="w-full py-3 md:py-4 px-3 md:px-4 rounded-xl bg-soul-presence/20 border border-soul-presence/50 text-soul-presence hover:bg-soul-presence/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all text-sm md:text-base min-h-[44px]"
                  aria-label={cameraStream ? 'Camera is active' : 'Start camera feed'}
                  aria-pressed={!!cameraStream}
                >
                  {cameraStream ? 'Camera Active' : 'Start Camera'}
                </button>

                <button
                  onClick={() => startScreenShare()}
                  className="w-full py-3 md:py-4 px-3 md:px-4 rounded-xl bg-soul-chronicle/20 border border-soul-chronicle/50 text-soul-chronicle hover:bg-soul-chronicle/30 transition-all text-sm md:text-base min-h-[44px]"
                  aria-label="Share your screen"
                >
                  Share Screen
                </button>

                <button
                  onClick={() => {/* TODO: Send test message */}}
                  className="w-full py-3 md:py-4 px-3 md:px-4 rounded-xl bg-soul-conductor/20 border border-soul-conductor/50 text-soul-conductor hover:bg-soul-conductor/30 transition-all text-sm md:text-base min-h-[44px]"
                  aria-label="Test voice command"
                >
                  Test Voice
                </button>
              </div>
            </GlassPanel>

            <ActionLog actions={session.assets_generated.map((asset: AssetReference) => ({
              id: asset.asset_id,
              type: asset.asset_type,
              description: `Generated ${asset.asset_type}`,
              status: 'completed',
              timestamp: asset.created_at,
            }))} />

            <GlassPanel title="Session Info" className="hidden md:block">
              <div className="text-xs md:text-sm space-y-2" role="region" aria-label="Session information">
                <p>
                  <span className="text-text-muted">Session ID:</span>
                  <br />
                  <span className="font-mono text-xs truncate block" aria-label={`Session ID: ${session.session_id}`}>{session.session_id}</span>
                </p>
                <p>
                  <span className="text-text-muted">Created:</span>
                  <br />
                  <span className="text-xs">{new Date(session.created_at).toLocaleDateString()}</span>
                </p>
                <p>
                  <span className="text-text-muted">Souls Connected:</span>
                  <br />
                  <span className="text-lg font-bold text-soul-presence" aria-live="polite">
                    {Object.values(session.souls).filter((soul) => soul.connected).length} / 3
                  </span>
                </p>
              </div>
            </GlassPanel>
          </div>
        </div>
      </main>
            {/* Global Toast Notifications */}
            <ToastContainer />
            </div>
          </ErrorBoundary>
  )
}

export default App
