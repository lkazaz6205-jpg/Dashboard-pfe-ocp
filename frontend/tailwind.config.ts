import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#060d1a",
        panel: "#0b1426",
        border: "#1a3555",
        critical: "#ef4444",
        warning: "#f59e0b",
        ok: "#22c55e",
        info: "#38bdf8"
      },
      boxShadow: {
        panel: "0 10px 30px rgba(3,9,20,0.45)"
      }
    }
  },
  plugins: []
} satisfies Config;
