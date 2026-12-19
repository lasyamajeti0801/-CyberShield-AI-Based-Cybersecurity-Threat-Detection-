/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        cyber: {
          black: '#050811',
          navy: '#0a0f1e',
          panel: '#0f172a',
          border: '#1e293b',
          cyan: '#06b6d4',
          purple: '#8b5cf6',
        },
      },
    },
  },
  plugins: [],
};
