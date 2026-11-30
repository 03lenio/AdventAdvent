// Klicks auf Dinge in der Hintergrund-Landschaft (Schneemann, Hüttentür, Geschenke, Weihnachtsmann).
// Die Landschaft liegt hinter der Seite und bekommt selbst keine Klicks. Deshalb wird am Fenster geprüft,
// ob an der Stelle nur leerer Hintergrund liegt und kein sichtbarer Inhalt der Seite.

const INTERACTIVE = 'a, button, input, select, textarea, label, summary, dialog, [tabindex], [contenteditable]'

const transparent = (/** @type {string} */ color) => color === 'transparent' || /[,/]\s*0\)$/.test(color)

/**
 * Liegt der Punkt auf Text innerhalb des Elements?
 * @param {Element} el
 * @param {number} x
 * @param {number} y
 */
function hitsText(el, x, y) {
  const range = document.createRange()
  range.selectNodeContents(el)
  for (const r of range.getClientRects()) {
    if (x >= r.left - 2 && x <= r.right + 2 && y >= r.top - 2 && y <= r.bottom + 2) return true
  }
  return false
}

/**
 * Leerer Hintergrund unter dem Zeiger? Inhalt der Seite sind Text, Knöpfe/Links/Felder, Grafiken
 * und Flächen mit eigener Farbe (Karten, Banner) – überall sonst darf der Klick in die Landschaft.
 * @param {MouseEvent} e
 */
export function onBackground(e) {
  const target = e.target
  const main = document.querySelector('main')
  if (!main || !(target instanceof Element)) return false
  if (target.contains(main)) return true // html, body, #app, main
  if (!main.contains(target) || target instanceof SVGElement || target.closest(INTERACTIVE)) return false
  for (let el = /** @type {Element | null} */ (target); el && el !== main; el = el.parentElement) {
    const style = getComputedStyle(el)
    if (style.backgroundImage !== 'none' || !transparent(style.backgroundColor)) return false
  }
  return !hitsText(target, e.clientX, e.clientY)
}

/**
 * Liegt der Zeiger über dem Element? Kleine Elemente bekommen eine Trefferfläche von mindestens minSize Pixeln.
 * @param {MouseEvent} e
 * @param {Element | undefined} el
 * @param {number} [minSize]
 */
export function within(e, el, minSize = 0) {
  if (!el) return false
  const r = el.getBoundingClientRect()
  const padX = Math.max(0, (minSize - r.width) / 2)
  const padY = Math.max(0, (minSize - r.height) / 2)
  return (
    e.clientX >= r.left - padX && e.clientX <= r.right + padX && e.clientY >= r.top - padY && e.clientY <= r.bottom + padY
  )
}

export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
