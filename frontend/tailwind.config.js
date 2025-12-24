/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      boxShadow: {
        phone: "0 10px 30px rgba(0,0,0,0.15)"
      }
    },
  },
  plugins: [],
}
