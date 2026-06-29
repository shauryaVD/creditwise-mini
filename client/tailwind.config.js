/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#102033",
        muted: "#667085",
        line: "#dbe4ee",
        brand: {
          50: "#eef8ff",
          100: "#d9f0ff",
          600: "#1264d8",
          700: "#0b4fb1"
        },
        mint: {
          50: "#effaf5",
          600: "#16845a",
          700: "#0f6847"
        },
        amber: {
          50: "#fff8e6",
          600: "#b7791f"
        }
      },
      boxShadow: {
        panel: "0 10px 30px rgba(15, 35, 55, 0.08)"
      }
    }
  },
  plugins: []
};
