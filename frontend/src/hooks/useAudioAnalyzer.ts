import { useEffect, useRef, useState, useCallback } from 'react'

interface UseAudioAnalyzerReturn {
  analyzer: AnalyserNode | null
  frequencyData: Uint8Array | null
  startAnalysis: () => void
  stopAnalysis: () => void
  isAnalyzing: boolean
}

export function useAudioAnalyzer(stream: MediaStream | null): UseAudioAnalyzerReturn {
  const [analyzer, setAnalyzer] = useState<AnalyserNode | null>(null)
  const [frequencyData, setFrequencyData] = useState<Uint8Array | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const audioContextRef = useRef<AudioContext | null>(null)
  const sourceRef = useRef<MediaStreamAudioSourceNode | null>(null)
  const animationFrameRef = useRef<number>(0)

  const startAnalysis = useCallback(() => {
    if (!stream || isAnalyzing) return

    try {
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)()
      audioContextRef.current = audioContext

      const source = audioContext.createMediaStreamSource(stream)
      sourceRef.current = source

      const analyserNode = audioContext.createAnalyser()
      analyserNode.fftSize = 256
      analyserNode.smoothingTimeConstant = 0.8

      source.connect(analyserNode)

      setAnalyzer(analyserNode)
      setIsAnalyzing(true)

      // Start animation loop to update frequency data
      const updateData = () => {
        if (analyserNode) {
          const data = new Uint8Array(analyserNode.frequencyBinCount)
          analyserNode.getByteFrequencyData(data)
          setFrequencyData(data)
        }
        animationFrameRef.current = requestAnimationFrame(updateData)
      }

      updateData()
    } catch (error) {
      console.error('Audio analyzer error:', error)
    }
  }, [stream, isAnalyzing])

  const stopAnalysis = useCallback(() => {
    if (animationFrameRef.current) {
      cancelAnimationFrame(animationFrameRef.current)
    }

    if (sourceRef.current) {
      sourceRef.current.disconnect()
      sourceRef.current = null
    }

    if (audioContextRef.current) {
      audioContextRef.current.close()
      audioContextRef.current = null
    }

    setAnalyzer(null)
    setFrequencyData(null)
    setIsAnalyzing(false)
  }, [])

  useEffect(() => {
    return () => {
      stopAnalysis()
    }
  }, [stopAnalysis])

  return {
    analyzer,
    frequencyData,
    startAnalysis,
    stopAnalysis,
    isAnalyzing,
  }
}
