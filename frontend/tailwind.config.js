/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#0f0f0f",
        card: "#1a1a1a",
        "card-elevated": "#222222",
        "border-subtle": "rgba(255, 255, 255, 0.08)",
        "border-strong": "rgba(255, 255, 255, 0.14)",
        accent: {
          DEFAULT: "#38bdf8",
          muted: "rgba(56, 189, 248, 0.14)",
        },
        cream: "#f5f4ef",
        status: {
          green: "#10b981",
          amber: "#f59e0b",
          red: "#f43f5e",
        },
        muted: {
          DEFAULT: "#8e8e93",
          foreground: "#a1a1aa",
        },
      },
      fontFamily: {
        sans: ["Manrope", "system-ui", "sans-serif"],
        display: ["Space Grotesk", "Manrope", "system-ui", "sans-serif"],
      },
      borderRadius: {
        card: "16px",
      },
      transitionDuration: {
        ui: "180ms",
      },
    },
  },
  plugins: [],
};
