/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Custom dark mode palette if needed, but standard slate/zinc works well for Ableton style
        background: '#121212',
        surface: '#1E1E1E',
        primary: '#1DB954', // Spotify Green-ish
        secondary: '#535353',
      }
    },
  },
  plugins: [],
}
