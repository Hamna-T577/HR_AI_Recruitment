/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  // preflight disabled: this project mixes new Tailwind-based chat
  // components with the existing plain-CSS pages (styles.css). Tailwind's
  // base reset would otherwise strip default browser styling those pages
  // rely on.
  corePlugins: { preflight: false },
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        sans: ["'Inter'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
      colors: {
        canvas: "#F6F7F5",
        ink: {
          DEFAULT: "#12151A",
          light: "#4A5160",
          faint: "#8A8F99",
        },
        line: "#E4E6E2",
        surface: "#FFFFFF",
        brand: {
          50: "#ECFAF6",
          100: "#D2F1E7",
          300: "#79D5BC",
          500: "#0E8F73",
          600: "#0B7460",
          700: "#095E4E",
        },
        copilot: {
          50: "#F4F0FD",
          100: "#E6DCFB",
          400: "#9B7BEF",
          500: "#7C4FE0",
          600: "#6435C4",
        },
        warn: "#B45309",
        danger: "#C0392B",
      },
      borderRadius: {
        xl: "14px",
        "2xl": "20px",
      },
      boxShadow: {
        soft: "0 1px 2px rgba(18,21,26,0.04), 0 8px 24px -12px rgba(18,21,26,0.10)",
        lift: "0 4px 10px rgba(18,21,26,0.06), 0 16px 32px -16px rgba(18,21,26,0.16)",
      },
      keyframes: {
        "fade-in": {
          "0%": { opacity: 0, transform: "translateY(4px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
        "pulse-dot": {
          "0%, 80%, 100%": { transform: "scale(0.6)", opacity: 0.4 },
          "40%": { transform: "scale(1)", opacity: 1 },
        },
      },
      animation: {
        "fade-in": "fade-in 0.25s ease-out",
        "pulse-dot": "pulse-dot 1.2s infinite ease-in-out",
      },
    },
  },
  plugins: [],
};
