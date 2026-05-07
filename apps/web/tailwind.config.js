/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        bricolage: ['"Bricolage Grotesque"', 'sans-serif'],
        outfit: ['Outfit', 'sans-serif'],
      },
      colors: {
        primary: {
          50: '#F0F7FF',
          100: '#E0EFFF',
          200: '#B8DBFF',
          300: '#8AC3FF',
          400: '#52A5FF',
          500: '#2B83FF',
          600: '#0A5DFF',
          700: '#0047E6',
          800: '#0038BA',
          900: '#003094',
          950: '#00206B',
        },
      }
    },
  },
  plugins: [],
}

