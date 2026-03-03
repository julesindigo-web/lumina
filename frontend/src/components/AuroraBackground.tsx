import { useRef, useMemo, useEffect, useState } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Points, PointMaterial } from '@react-three/drei'
import * as THREE from 'three'

// Mobile detection for performance optimization
const isMobile = () => typeof window !== 'undefined' && /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)

// Adjust particle count based on device
const getParticleCount = () => isMobile() ? 1200 : 2400

interface ParticleData {
  position: THREE.Vector3
  baseVelocity: THREE.Vector3
  velocity: THREE.Vector3
  color: THREE.Color
  size: number
  baseSize: number
  life: number
  maxLife: number
  phase: number // For orbital motion
  orbitalRadius: number
  orbitalSpeed: number
}

// Simplex noise for organic movement
function noise(x: number, y: number, z: number): number {
  const X = Math.floor(x) & 255
  const Y = Math.floor(y) & 255
  const Z = Math.floor(z) & 255
  x -= Math.floor(x)
  y -= Math.floor(y)
  z -= Math.floor(z)
  
  const u = fade(x)
  const v = fade(y)
  const w = fade(z)
  
  const A = p[X] + Y
  const AA = p[A] + Z
  const AB = p[A + 1] + Z
  const B = p[X + 1] + Y
  const BA = p[B] + Z
  const BB = p[B + 1] + Z
  
  return lerp(
    w,
    lerp(
      v,
      lerp(u, grad(p[AA], x, y, z), grad(p[BA], x - 1, y, z)),
      lerp(u, grad(p[AB], x, y - 1, z), grad(p[BB], x - 1, y - 1, z))
    ),
    lerp(
      v,
      lerp(u, grad(p[AA + 1], x, y, z - 1), grad(p[BA + 1], x - 1, y, z - 1)),
      lerp(u, grad(p[AB + 1], x, y - 1, z - 1), grad(p[BB + 1], x - 1, y - 1, z - 1))
    )
  )
}

function fade(t: number): number {
  return t * t * t * (t * (t * 6 - 15) + 10)
}

function lerp(t: number, a: number, b: number): number {
  return a + t * (b - a)
}

function grad(hash: number, x: number, y: number, z: number): number {
  const h = hash & 15
  const u = h < 8 ? x : y
  const v = h < 4 ? y : h === 12 || h === 14 ? x : z
  return ((h & 1) === 0 ? u : -u) + ((h & 2) === 0 ? v : -v)
}

// Permutation table for noise
const p = new Array(512)
for (let i = 0; i < 256; i++) {
  p[i] = p[i + 256] = Math.floor(Math.random() * 256)
}

function AuroraParticles({ activity }: { activity: { presence: number; chronicle: number; conductor: number } }) {
  const pointsRef = useRef<THREE.Points>(null)
  const mouseRef = useRef<THREE.Vector2>(new THREE.Vector2(0, 0))
  const [isMobile, setIsMobile] = useState(false)

  useEffect(() => {
    setIsMobile(/Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent))
  }, [])

  // Calculate blended color based on soul activities with smoother transitions
  const blendedColor = useMemo(() => {
    const total = activity.presence + activity.chronicle + activity.conductor
    if (total === 0) return new THREE.Color('oklch(0.65 0.15 250)')

    const presenceRatio = activity.presence / total
    const chronicleRatio = activity.chronicle / total
    const conductorRatio = activity.conductor / total

    // Soul colors
    const presenceColor = new THREE.Color('oklch(0.75 0.18 35)')
    const chronicleColor = new THREE.Color('oklch(0.65 0.22 310)')
    const conductorColor = new THREE.Color('oklch(0.70 0.15 200)')

    // Use weighted average with power curve for more vibrant blending
    const power = 1.5
    const blended = new THREE.Color()
    blended.add(
      presenceColor.clone().multiplyScalar(Math.pow(presenceRatio, power))
    ).add(
      chronicleColor.clone().multiplyScalar(Math.pow(chronicleRatio, power))
    ).add(
      conductorColor.clone().multiplyScalar(Math.pow(conductorRatio, power))
    )
    
    // Manual normalization (THREE.Color doesn't have normalize method)
    const sum = blended.r + blended.g + blended.b
    if (sum > 0) {
      blended.r /= sum
      blended.g /= sum
      blended.b /= sum
    }

    return blended
  }, [activity])

  // Calculate activity intensity for particle effects
  const intensity = useMemo(() => {
    return Math.min(1, (activity.presence + activity.chronicle + activity.conductor) / 3)
  }, [activity])

  const particles = useMemo(() => {
    const count = getParticleCount()
    const data: ParticleData[] = []
    const geometry = new THREE.BufferGeometry()
    const positions = new Float32Array(count * 3)
    const colors = new Float32Array(count * 3)
    const sizes = new Float32Array(count)

    for (let i = 0; i < count; i++) {
      // Distribute particles in a dome shape with more variation
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(1 - 2 * Math.random())
      const radius = 50 + Math.random() * 100

      const x = radius * Math.sin(phi) * Math.cos(theta)
      const y = radius * Math.sin(phi) * Math.sin(theta) * 0.6
      const z = radius * Math.cos(phi)

      positions[i * 3] = x
      positions[i * 3 + 1] = y
      positions[i * 3 + 2] = z

      // Base velocity with orbital component
      const orbitalSpeed = 0.001 + Math.random() * 0.002
      const orbitalRadius = 20 + Math.random() * 30
      
      const baseVelocity = new THREE.Vector3(
        (Math.random() - 0.5) * 0.01,
        (Math.random() - 0.5) * 0.005,
        (Math.random() - 0.5) * 0.01
      )

      // Life with variation
      const life = Math.random()
      const maxLife = 1 + Math.random() * 3

      // Size with more dramatic variation
      const size = 0.3 + Math.random() * 2.5
      const baseSize = size

      // Random phase for orbital motion
      const phase = Math.random() * Math.PI * 2

      data.push({
        position: new THREE.Vector3(x, y, z),
        baseVelocity,
        velocity: baseVelocity.clone(),
        color: blendedColor.clone(),
        size,
        baseSize,
        life,
        maxLife,
        phase,
        orbitalRadius,
        orbitalSpeed,
      })

      colors[i * 3] = blendedColor.r
      colors[i * 3 + 1] = blendedColor.g
      colors[i * 3 + 2] = blendedColor.b
      sizes[i] = size
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1))

    return { geometry, data, count }
  }, [blendedColor, isMobile])

  useFrame((state) => {
    if (!pointsRef.current) return

    const time = state.clock.elapsedTime
    const positions = pointsRef.current.geometry.attributes.position as THREE.BufferAttribute
    const colors = pointsRef.current.geometry.attributes.color as THREE.BufferAttribute
    const sizes = pointsRef.current.geometry.attributes.size as THREE.BufferAttribute

    for (let i = 0; i < particles.count; i++) {
      const particle = particles.data[i]

      // Apply Perlin-like noise for organic movement
      const noiseX = noise(
        particle.position.x * 0.01 + time * 0.1,
        particle.position.y * 0.01,
        particle.position.z * 0.01
      ) * 0.5
      const noiseY = noise(
        particle.position.y * 0.01 + time * 0.1,
        particle.position.z * 0.01,
        particle.position.x * 0.01
      ) * 0.3
      const noiseZ = noise(
        particle.position.z * 0.01 + time * 0.1,
        particle.position.x * 0.01,
        particle.position.y * 0.01
      ) * 0.5

      // Orbital motion around center
      const orbitalAngle = time * particle.orbitalSpeed + particle.phase
      const orbitalX = Math.cos(orbitalAngle) * particle.orbitalRadius * 0.1
      const orbitalZ = Math.sin(orbitalAngle) * particle.orbitalRadius * 0.1

      // Mouse repulsion (subtle)
      const mouseInfluence = 0.02 * intensity
      const toMouse = new THREE.Vector3(
        mouseRef.current.x * 50 - particle.position.x,
        mouseRef.current.y * 50 - particle.position.y,
        0
      )
      const mouseDistance = toMouse.length()
      if (mouseDistance < 30) {
        toMouse.normalize().multiplyScalar(mouseInfluence * (1 - mouseDistance / 30))
      }

      // Update velocity with noise, orbital, and mouse influence
      particle.velocity.copy(particle.baseVelocity)
      particle.velocity.x += noiseX * 0.01 + orbitalX + (toMouse.x * 0.1)
      particle.velocity.y += noiseY * 0.005
      particle.velocity.z += noiseZ * 0.01 + orbitalZ + (toMouse.z * 0.1)

      // Apply velocity with damping
      particle.position.add(particle.velocity)
      particle.velocity.multiplyScalar(0.98)

      // Wrap around bounds with smoother transitions
      const bounds = { x: 150, y: 80, z: 150 }
      if (Math.abs(particle.position.x) > bounds.x) {
        particle.position.x = -Math.sign(particle.position.x) * bounds.x
        particle.velocity.x *= -0.8
      }
      if (Math.abs(particle.position.y) > bounds.y) {
        particle.position.y = -Math.sign(particle.position.y) * bounds.y
        particle.velocity.y *= -0.8
      }
      if (Math.abs(particle.position.z) > bounds.z) {
        particle.position.z = -Math.sign(particle.position.z) * bounds.z
        particle.velocity.z *= -0.8
      }

      // Update life with intensity-based speed
      particle.life -= 0.003 + intensity * 0.003
      if (particle.life <= 0) {
        particle.life = particle.maxLife
        particle.position.set(
          (Math.random() - 0.5) * 200,
          (Math.random() - 0.5) * 120,
          (Math.random() - 0.5) * 200
        )
        // Reset velocity with random direction
        particle.velocity.set(
          (Math.random() - 0.5) * 0.02,
          (Math.random() - 0.5) * 0.01,
          (Math.random() - 0.5) * 0.02
        )
      }

      // Update buffers
      positions.setXYZ(
        i,
        particle.position.x,
        particle.position.y,
        particle.position.z
      )

      // Dynamic alpha based on life and intensity
      const lifeAlpha = particle.life / particle.maxLife
      const pulseAlpha = 0.7 + Math.sin(time * 2 + particle.phase) * 0.3 * intensity
      const alpha = lifeAlpha * pulseAlpha

      // Color with dynamic brightness based on intensity
      const brightness = 0.8 + intensity * 0.4
      colors.setXYZ(
        i,
        blendedColor.r * alpha * brightness,
        blendedColor.g * alpha * brightness,
        blendedColor.b * alpha * brightness
      )

      // Size pulsing based on activity
      const pulseSize = 1 + Math.sin(time * 3 + particle.phase) * 0.2 * intensity
      sizes.setX(i, particle.baseSize * alpha * pulseSize)
    }

    positions.needsUpdate = true
    colors.needsUpdate = true
    sizes.needsUpdate = true

    // Slow rotation with intensity modulation
    pointsRef.current.rotation.y += 0.0003 + intensity * 0.0002
    pointsRef.current.rotation.x = Math.sin(time * 0.1) * 0.05
  })

  return (
    <Points ref={pointsRef} geometry={particles.geometry} stride={3}>
      <PointMaterial
        transparent
        vertexColors
        size={1}
        sizeAttenuation
        depthWrite={false}
        blending={THREE.AdditiveBlending}
        opacity={0.8}
      />
    </Points>
  )
}

// Gradient overlay component for atmospheric depth
function GradientOverlay() {
  return (
    <>
      <mesh position={[0, 0, -50]} scale={[300, 200, 1]}>
        <planeGeometry />
        <meshBasicMaterial
          transparent
          opacity={0.15}
          color={new THREE.Color('oklch(0.65 0.15 250)')}
          blending={THREE.AdditiveBlending}
          depthWrite={false}
        />
      </mesh>
      <mesh position={[0, 0, 50]} scale={[300, 200, 1]}>
        <planeGeometry />
        <meshBasicMaterial
          transparent
          opacity={0.1}
          color={new THREE.Color('oklch(0.75 0.18 35)')}
          blending={THREE.AdditiveBlending}
          depthWrite={false}
        />
      </mesh>
    </>
  )
}

export function AuroraBackground({ activity }: { activity: { presence: number; chronicle: number; conductor: number } }) {
  const mouseRef = useRef<THREE.Vector2>(new THREE.Vector2(0, 0))

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      mouseRef.current.x = (e.clientX / window.innerWidth) * 2 - 1
      mouseRef.current.y = -(e.clientY / window.innerHeight) * 2 + 1
    }

    const handleTouchMove = (e: TouchEvent) => {
      if (e.touches.length > 0) {
        mouseRef.current.x = (e.touches[0].clientX / window.innerWidth) * 2 - 1
        mouseRef.current.y = -(e.touches[0].clientY / window.innerHeight) * 2 + 1
      }
    }

    window.addEventListener('mousemove', handleMouseMove)
    window.addEventListener('touchmove', handleTouchMove)

    return () => {
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('touchmove', handleTouchMove)
    }
  }, [])

  return (
    <div className="fixed inset-0 z-0">
      <Canvas
        camera={{ position: [0, 0, 100], fov: 60 }}
        style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}
        dpr={isMobile() ? 1 : window.devicePixelRatio} // Optimize for mobile
      >
        <color attach="background" args={['oklch(0.05 0.01 250)']} />
        <fog attach="fog" args={['oklch(0.05 0.01 250)', 80, 250]} />
        <AuroraParticles activity={activity} />
        <GradientOverlay />
      </Canvas>
    </div>
  )
}
