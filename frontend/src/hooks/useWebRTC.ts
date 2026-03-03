import { useState, useCallback, useEffect, useRef } from 'react'

interface UseWebRTCReturn {
  cameraStream: MediaStream | null
  screenStream: MediaStream | null
  audioStream: MediaStream | null
  startCamera: () => Promise<void>
  stopCamera: () => void
  startScreenShare: () => Promise<void>
  stopScreenShare: () => void
  startAudioCapture: () => Promise<void>
  stopAudioCapture: () => void
  hasCameraPermission: boolean
  hasMicrophonePermission: boolean
  hasScreenPermission: boolean
  error: string | null
}

export function useWebRTC(): UseWebRTCReturn {
  const [cameraStream, setCameraStream] = useState<MediaStream | null>(null)
  const [screenStream, setScreenStream] = useState<MediaStream | null>(null)
  const [audioStream, setAudioStream] = useState<MediaStream | null>(null)
  const [hasCameraPermission, setHasCameraPermission] = useState(false)
  const [hasMicrophonePermission, setHasMicrophonePermission] = useState(false)
  const [hasScreenPermission, setHasScreenPermission] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const cameraRef = useRef<MediaStream | null>(null)
  const screenRef = useRef<MediaStream | null>(null)
  const audioRef = useRef<MediaStream | null>(null)

  const startCamera = useCallback(async () => {
    try {
      setError(null)
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
          frameRate: { ideal: 30 },
        },
        audio: false,
      })

      // Check if we got video tracks
      const videoTracks = stream.getVideoTracks()
      if (videoTracks.length > 0) {
        setHasCameraPermission(true)
        setCameraStream(stream)
        cameraRef.current = stream
      } else {
        throw new Error('No video track received')
      }
    } catch (err: any) {
      console.error('Camera access error:', err)
      setError(err.message || 'Failed to access camera')
      setHasCameraPermission(false)
    }
  }, [])

  const stopCamera = useCallback(() => {
    if (cameraRef.current) {
      cameraRef.current.getTracks().forEach((track) => track.stop())
      setCameraStream(null)
      cameraRef.current = null
      setHasCameraPermission(false)
    }
  }, [])

  const stopScreenShare = useCallback(() => {
    if (screenRef.current) {
      screenRef.current.getTracks().forEach((track) => track.stop())
      setScreenStream(null)
      screenRef.current = null
      setHasScreenPermission(false)
    }
  }, [])

  const startScreenShare = useCallback(async () => {
    try {
      setError(null)
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: true,
        audio: false,
      })

      const videoTracks = stream.getVideoTracks()
      if (videoTracks.length > 0) {
        setHasScreenPermission(true)
        setScreenStream(stream)
        screenRef.current = stream

        // Handle when user stops sharing via browser UI
        videoTracks[0].onended = () => {
          stopScreenShare()
        }
      } else {
        throw new Error('No video track received')
      }
    } catch (err: any) {
      console.error('Screen share error:', err)
      setError(err.message || 'Failed to share screen')
      setHasScreenPermission(false)
    }
  }, [stopScreenShare])


  const startAudioCapture = useCallback(async () => {
    try {
      setError(null)
      const stream = await navigator.mediaDevices.getUserMedia({
        video: false,
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          sampleRate: 44100,
        },
      })

      const audioTracks = stream.getAudioTracks()
      if (audioTracks.length > 0) {
        setHasMicrophonePermission(true)
        setAudioStream(stream)
        audioRef.current = stream
      } else {
        throw new Error('No audio track received')
      }
    } catch (err: any) {
      console.error('Audio capture error:', err)
      setError(err.message || 'Failed to access microphone')
      setHasMicrophonePermission(false)
    }
  }, [])

  const stopAudioCapture = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.getTracks().forEach((track) => track.stop())
      setAudioStream(null)
      audioRef.current = null
      setHasMicrophonePermission(false)
    }
  }, [])

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopCamera()
      stopScreenShare()
      stopAudioCapture()
    }
  }, [stopCamera, stopScreenShare, stopAudioCapture])

  return {
    cameraStream,
    screenStream,
    audioStream,
    startCamera,
    stopCamera,
    startScreenShare,
    stopScreenShare,
    startAudioCapture,
    stopAudioCapture,
    hasCameraPermission,
    hasMicrophonePermission,
    hasScreenPermission,
    error,
  }
}
