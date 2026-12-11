/** @type {import('tailwindcss').Config} */
export default {
  content: ['./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}'],
  theme: {
    extend: {
      colors: {
        porcelain: {
          DEFAULT: '#F8FAFC',
          soft: '#EFF4FA',
          border: '#DCE4F0',
        },
        sapphire: {
          DEFAULT: '#0F2342',
          deep: '#142B54',
          mid: '#16325C',
        },
        cobalt: {
          DEFAULT: '#1D3E78',
          soft: '#E4ECF7',
        },
        gold: {
          DEFAULT: '#D4AF37',
          dark: '#856014',
          champagne: '#FFF1B8',
        },
        ink: {
          DEFAULT: '#0F172A',
          muted: '#475569',
          subtle: '#64748B',
        },
        status: {
          success: '#0F766E',
          error: '#B91C1C',
        },
      },
      fontFamily: {
        display: ['goodnight', 'Cormorant Garamond', 'Georgia', 'serif'],
        serif: ['Cormorant Garamond', 'Georgia', 'serif'],
        sans: ['Plus Jakarta Sans', 'system-ui', '-apple-system', 'sans-serif'],
      },
      backgroundImage: {
        'sapphire-radial': 'radial-gradient(ellipse at 50% 35%, #224D8A 0%, #16325C 45%, #0F2342 100%)',
        'bronze-metallic': 'linear-gradient(135deg, #9B6F1E 0%, #D4AF37 28%, #FFF1B8 52%, #C9972C 78%, #8F6417 100%)',
      },
    },
  },
  variants: {},
  plugins: [],
};
