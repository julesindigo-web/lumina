import { useRef, useMemo } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Points, PointMaterial } from '@react-three/drei'
import * as THREE from 'three'

const PARTICLE_COUNT = 2400

interface ParticleData {
  position: THREE.Vector3
  velocity: THREE.Vector3
  color: THREE.Color
  size: number
  life: number
  maxLife: number
}

function AuroraParticles({ activity }: { activity: { presence: number; chronicle: number; conductor: number } }) {
  const pointsRef = useRef<THREE.Points>(null)

  // Calculate blended color based on soul activities
  const blendedColor = useMemo(() => {
    const total = activity.presence + activity.chronicle + activity.conductor
    if (total === 0) return new THREE.Color('oklch(0.65 0.15 250)')

    const presenceRatio = activity.presence / total
    const chronicleRatio = activity.chronicle / total
    const conductorRatio = activity.conductor / total

    // Soul colors in linear RGB for blending
    const presenceColor = new THREE.Color('oklch(0.75 0.18 35)')
    const chronicleColor = new THREE.Color('oklch(0.65 0.22 310)')
    const conductorColor = new THREE.Color('oklch(0.70 0.15 200)')

    const blended = new THREE.Color()
    blended.add(
      presenceColor.clone().multiplyScalar(presenceRatio)
    ).add(
      chronicleColor.clone().multiplyScalar(chronicleRatio)
    ).add(
      conductorColor.clone().multiplyScalar(conductorRatio)
    )

    return blended
  }, [activity])

  const particles = useMemo(() => {
    const data: ParticleData[] = []
    const geometry = new THREE.BufferGeometry()
    const positions = new Float32Array(PARTICLE_COUNT * 3)
    const colors = new Float32Array(PARTICLE_COUNT * 3)
    const sizes = new Float32Array(PARTICLE_COUNT)

    for (let i = 0; i < PARTICLE_COUNT; i++) {
      // Distribute particles in a dome shape
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(1 - 2 * Math.random()) // Uniform on sphere
      const radius = 50 + Math.random() * 100

      const x = radius * Math.sin(phi) * Math.cos(theta)
      const y = radius * Math.sin(phi) * Math.sin(theta) * 0.6 // Flatten vertically
      const z = radius * Math.cos(phi)

      positions[i * 3] = x
      positions[i * 3 + 1] = y
      positions[i * 3 + 2] = z

      // Random velocities for movement
      const velocity = new THREE.Vector3(
        (Math.random() - 0.5) * 0.02,
        (Math.random() - 0.5) * 0.01,
        (Math.random() - 0.5) * 0.02
      )

      // Random life for fading
      const life = Math.random()
      const maxLife = 1 + Math.random() * 2

      // Size variation
      const size = 0.5 + Math.random() * 2

      data.push({
        position: new THREE.Vector3(x, y, z),
        velocity,
        color: blendedColor.clone(),
        size,
        life,
        maxLife,
      })

      colors[i * 3] = blendedColor.r
      colors[i * 3 + 1] = blendedColor.g
      colors[i * 3 + 2] = blendedColor.b
      sizes[i] = size
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1))

    return { geometry, data }
  }, [blendedColor])

  useFrame(() => {
    if (!pointsRef.current) return

    const positions = pointsRef.current.geometry.attributes.position as THREE.BufferAttribute
    const colors = pointsRef.current.geometry.attributes.color as THREE.BufferAttribute
    const sizes = pointsRef.current.geometry.attributes.size as THREE.BufferAttribute

    for (let i = 0; i < PARTICLE_COUNT; i++) {
      const particle = particles.data[i]

      // Update position
      particle.position.add(particle.velocity)

      // Wrap around bounds
      if (Math.abs(particle.position.x) > 150) particle.velocity.x *= -1
      if (Math.abs(particle.position.y) > 80) particle.velocity.y *= -1
      if (Math.abs(particle.position.z) > 150) particle.velocity.z *= -1

      // Update life
      particle.life -= 0.005
      if (particle.life <= 0) {
        particle.life = particle.maxLife
        particle.position.set(
          (Math.random() - 0.5) * 200,
          (Math.random() - 0.5) * 120,
          (Math.random() - 0.5) * 200
        )
      }

      // Update buffers
      positions.setXYZ(
        i,
        particle.position.x,
        particle.position.y,
        particle.position.z
      )

      // Fade based on life
      const alpha = particle.life / particle.maxLife
      colors.setXYZ(
        i,
        blendedColor.r * alpha,
        blendedColor.g * alpha,
        blendedColor.b * alpha
      )

      sizes.setX(i, particle.size * alpha)
    }

    positions.needsUpdate = true
    colors.needsUpdate = true
    sizes.needsUpdate = true

    // Rotate entire system slowly
    pointsRef.current.rotation.y += 0.0005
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
      />
    </Points>
  )
}

export function AuroraBackground({ activity }: { activity: { presence: number; chronicle: number; conductor: number } }) {
  return (
    <div className="fixed inset-0 z-0">
      <Canvas
        camera={{ position: [0, 0, 100], fov: 60 }}
        style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}
      >
        <color attach="background" args={['oklch(0.05 0.01 250)']} />
        <fog attach="fog" args={['oklch(0.05 0.01 250)', 100, 300]} />
        <AuroraParticles activity={activity} />
      </Canvas>
    </div>
  )
}
