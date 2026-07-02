import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: "#0A0D12",
          surface: "#11151C",
          raised: "#171C25",
          hover: "#1D232E",
        },
        border: {
          DEFAULT: "#232A35",
          subtle: "#1A2029",
        },
        ink: {
          DEFAULT: "#F4F6F8",
          muted: "#8B95A3",
          faint: "#5C6573",
        },
        pitch: {
          50: "#EAFBF1",
          400: "#3DDC84",
          500: "#22C55E",
          600: "#16A34A",
          700: "#0F7A38",
        },
        live: {
          DEFAULT: "#FF3B3B",
          dim: "#3A1418",
        },
      },
      fontFamily: {
        display: ["var(--font-barlow-condensed)", "sans-serif"],
        sans: ["var(--font-inter)", "sans-serif"],
        mono: ["var(--font-jetbrains)", "monospace"],
      },
      boxShadow: {
        card: "0 1px 0 0 rgba(255,255,255,0.03) inset, 0 8px 24px -12px rgba(0,0,0,0.5)",
        glow: "0 0 0 1px rgba(34,197,94,0.3), 0 0 24px -4px rgba(34,197,94,0.35)",
      },
      keyframes: {
        pulseLive: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.35" },
        },
        rise: {
          "0%": { opacity: "0", transform: "translateY(6px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "pulse-live": "pulseLive 1.6s ease-in-out infinite",
        rise: "rise 0.35s ease-out both",
      },
    },
  },
  plugins: [],
};
export default config;
