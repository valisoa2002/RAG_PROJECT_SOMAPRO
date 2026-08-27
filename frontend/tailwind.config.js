/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "Segoe UI", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [require("daisyui")],
  daisyui: {
    themes: [
      {
        valisoaLight: {
          primary: "#3B82F6",
          "primary-content": "#FFFFFF",
          secondary: "#1DB954",
          accent: "#F97316",
          neutral: "#1E293B",
          "neutral-content": "#F1F5F9",
          "base-100": "#FFFFFF",
          "base-200": "#F8F9FA",
          "base-300": "#E8E8E8",
          "base-content": "#1A1A1A",
          info: "#3B82F6",
          success: "#1DB954",
          warning: "#F59E0B",
          error: "#E74C3C",
        },
      },
      {
        valisoaDark: {
          primary: "#3B82F6",
          "primary-content": "#FFFFFF",
          secondary: "#4ADE80",
          accent: "#FB923C",
          neutral: "#0F172A",
          "neutral-content": "#E2E8F0",
          "base-100": "#1E293B",
          "base-200": "#0F172A",
          "base-300": "#334155",
          "base-content": "#F1F5F9",
          info: "#60A5FA",
          success: "#4ADE80",
          warning: "#FBBF24",
          error: "#F87171",
        },
      },
    ],
    darkTheme: "valisoaDark",
  },
};
