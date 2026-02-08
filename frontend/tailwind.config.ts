import type { Config } from "tailwindcss";

export default {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#050505",
        foreground: "#EDEDED",
        card: {
          DEFAULT: "#0A0A0A",
          foreground: "#EDEDED",
        },
        popover: {
          DEFAULT: "#0A0A0A",
          foreground: "#EDEDED",
        },
        primary: {
          DEFAULT: "#00FF88",
          foreground: "#050505",
        },
        secondary: {
          DEFAULT: "#1A1A1A",
          foreground: "#EDEDED",
        },
        muted: {
          DEFAULT: "#1A1A1A",
          foreground: "#888888",
        },
        accent: {
          DEFAULT: "#2A2A2A",
          foreground: "#EDEDED",
        },
        destructive: {
          DEFAULT: "#FF3366",
          foreground: "#EDEDED",
        },
        border: "#222222",
        input: "#1A1A1A",
        ring: "#00FF88",
      },
      borderRadius: {
        lg: "0.5rem",
        md: "0.375rem",
        sm: "0.25rem",
      },
      keyframes: {
        pulse: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.5" },
        },
        slideIn: {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(0)" },
        },
      },
      animation: {
        pulse: "pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        slideIn: "slideIn 0.3s ease-out",
      },
    },
  },
  plugins: [],
} satisfies Config;
