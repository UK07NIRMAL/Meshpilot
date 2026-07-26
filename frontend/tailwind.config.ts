import type { Config } from "tailwindcss";

export default {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          DEFAULT: "#0B0E14",
          surface: "#12161F",
          raised: "#171C28",
          border: "#232838",
        },
        signal: {
          DEFAULT: "#5EEAD4",
          dim: "#2DD4BF",
          bright: "#99F6E4",
        },
        alert: {
          DEFAULT: "#F0B429",
          dim: "#D69E1F",
        },
        text: {
          DEFAULT: "#E7EAF0",
          muted: "#8891A5",
          faint: "#5B6478",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      borderRadius: {
        card: "14px",
      },
      boxShadow: {
        card: "0 1px 0 0 rgba(255,255,255,0.03) inset, 0 8px 24px -12px rgba(0,0,0,0.6)",
        glow: "0 0 0 1px rgba(94,234,212,0.25), 0 0 24px -4px rgba(94,234,212,0.35)",
      },
      keyframes: {
        "pulse-line": {
          "0%": { strokeDashoffset: "24" },
          "100%": { strokeDashoffset: "0" },
        },
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "mesh-spin": {
          "0%": { transform: "rotate(0deg)" },
          "100%": { transform: "rotate(360deg)" },
        },
        "mesh-pulse": {
          "0%, 100%": { transform: "scale(1)", opacity: "0.9" },
          "50%": { transform: "scale(1.4)", opacity: "1" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.5s ease-out both",
        "mesh-spin": "mesh-spin 60s linear infinite",
        "mesh-pulse": "mesh-pulse 2.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
