/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        mint: {
          50: '#f0fbfb',
          100: '#d8f3f6',
          200: '#b5e7ed',
          500: '#0294a5',
          600: '#027a89',
          700: '#03636f'
        },
        lavender: {
          50: '#f5f6fe',
          100: '#e2e5fc',
          200: '#cbd0f9',
          500: '#7d7bf2',
          600: '#6764e5',
          700: '#524fd0'
        }
      },
      fontFamily: {
        outfit: ['Outfit', 'sans-serif']
      }
    },
  },
  plugins: [],
}
