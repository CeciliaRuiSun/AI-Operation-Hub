import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./hooks/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#172027",
        mist: "#f5f7f8",
        line: "#d9e0e4",
        fern: "#256f5b",
        coral: "#c95f46",
        gold: "#b6872c"
      },
      boxShadow: {
        soft: "0 10px 30px rgba(23, 32, 39, 0.08)"
      }
    }
  },
  plugins: []
};

export default config;

