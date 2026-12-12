// Tailwind settings for the career app. deploy/build_css.sh turns static/css/input.css into
// static/css/app.css (not in git), scanning the files below for class names.
// Brand guide: green-led on white. Navy text, dark green primary, light green secondary,
// gold only for small accents, blue and brown sparingly.
// Score bars: w-p0 ... w-p100 set a bar's width without an inline style attribute, which the
// Content-Security-Policy blocks (core/middleware.py). Safelisted because the number is filled in by Django.
const percentWidths = Object.fromEntries(Array.from({length: 101}, (_, i) => [`p${i}`, `${i}%`]));

module.exports = {
  safelist: [{pattern: /^w-p\d+$/}],
  content: [
    './templates/**/*.html',
    './*/templates/**/*.html',
    './static/js/**/*.js',
    './core/**/*.py',
    './talent/**/*.py',
  ],
  theme: {
    extend: {
      colors: {
        bcn: {
          navy: '#032742',
          green: '#1f7b44',
          'green-dark': '#17613a',
          leaf: '#65bc46',
          gold: '#f2af32',
          blue: '#0579ac',
          brown: '#75441b',
          bg: '#f5f7f6',
          line: '#d9e2dd',
          muted: '#4a5d6c',
        },
        // One step darker than Tailwind's slate-500 so small grey text passes WCAG AA (4.5:1) on the
        // page background #f5f7f6 too, not only on white (design check, 2026-12-12)
        slate: {500: '#5b6779'},
      },
      width: percentWidths,
      // Free stand-ins for the brand fonts (Grift, Aktiv Grotesk Extended); the font files are in static/fonts
      fontFamily: {
        sans: ['Archivo', 'system-ui', 'sans-serif'],
        heading: ['Outfit', 'Archivo', 'sans-serif'],
      },
    },
  },
};
