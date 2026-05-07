/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#1c2b33",
        panel: "#1c2b33",
        primary: "#20968b",
        secondary: "#f3a860",
        accent: "#20968b",
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      boxShadow: {
        'glow': '0 0 20px rgba(32, 150, 139, 0.2)',
      }
    },
  },
  plugins: [],
}
