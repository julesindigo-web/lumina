/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      // Responsive breakpoints following UI Mathematics §9
      screens: {
        'xs': '320px',   // Small phones
        'sm': '640px',   // Large phones, small tablets
        'md': '768px',   // Tablets
        'lg': '1024px',  // Small desktops
        'xl': '1280px',  // Standard desktops
        'xxl': '1536px', // Large desktops, ultrawide
      },
      colors: {
        // Soul colors (OKLCH format for perceptual uniformity)
        'soul-presence': {
          DEFAULT: 'oklch(0.75 0.18 35)',
          light: 'oklch(0.85 0.15 25)',
          dark: 'oklch(0.65 0.20 45)',
        },
        'soul-chronicle': {
          DEFAULT: 'oklch(0.65 0.22 310)',
          light: 'oklch(0.80 0.18 330)',
          dark: 'oklch(0.55 0.25 290)',
        },
        'soul-conductor': {
          DEFAULT: 'oklch(0.70 0.15 200)',
          light: 'oklch(0.85 0.12 220)',
          dark: 'oklch(0.60 0.18 180)',
        },
        // Glass system
        'glass-bg': 'rgba(13, 17, 23, 0.75)',
        'glass-border': 'rgba(255, 255, 255, 0.12)',
        'glass-highlight': 'rgba(255, 255, 255, 0.08)',
        // Space theme
        'void': 'oklch(0.05 0.01 250)',
        'void-light': 'oklch(0.10 0.02 250)',
        'void-dark': 'oklch(0.03 0.005 250)',
        // Semantic
        'surface': 'oklch(0.10 0.02 250)',
        'surface-hover': 'oklch(0.15 0.03 250)',
        'text-primary': 'oklch(0.98 0.01 250)',
        'text-secondary': 'oklch(0.75 0.02 250)',
        'text-muted': 'oklch(0.50 0.01 250)',
      },
      boxShadow: {
        'glow-presence': '0 0 20px rgba(245, 166, 35, 0.4), 0 0 40px rgba(245, 166, 35, 0.2)',
        'glow-chronicle': '0 0 20px rgba(139, 92, 246, 0.4), 0 0 40px rgba(139, 92, 246, 0.2)',
        'glow-conductor': '0 0 20px rgba(6, 182, 212, 0.4), 0 0 40px rgba(6, 182, 212, 0.2)',
        'inner-glow': 'inset 0 0 20px rgba(255, 255, 255, 0.05)',
      },
      backdropBlur: {
        'glass': '20px',
        'glass-heavy': '40px',
      },
      animation: {
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
        'glow-pulse': 'glow-pulse 3s ease-in-out infinite',
        'aurora': 'aurora 20s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        'glow-pulse': {
          '0%, 100%': { opacity: 0.6 },
          '50%': { opacity: 1 },
        },
        aurora: {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        },
      },
    },
  },
  plugins: [],
}
