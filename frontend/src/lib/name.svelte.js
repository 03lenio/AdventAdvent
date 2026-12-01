// Name, den der Schneemann erfragt: im localStorage gemerkt und app-weit reaktiv
// (der Schneemann setzt ihn, die Überschrift im Kalender zeigt ihn sofort).
// localStorage kann (z. B. im privaten Modus) fehlen – dann fragt der Schneemann eben jedes Mal.

const KEY = 'advent-name'
export const MAX_NAME = 30

function load() {
  try {
    return (localStorage.getItem(KEY) || '').slice(0, MAX_NAME)
  } catch {
    return ''
  }
}

export const visitor = $state({ name: load() })

/** @param {string} name leer = Namen vergessen */
export function setName(name) {
  visitor.name = name.trim().slice(0, MAX_NAME)
  try {
    if (visitor.name) localStorage.setItem(KEY, visitor.name)
    else localStorage.removeItem(KEY)
  } catch {
    /* egal */
  }
}

/** Genitiv: „Linas“, aber „Jonas’“ bei s, ß, x oder z am Ende. @param {string} name */
export function possessive(name) {
  return /[sßxz]$/i.test(name) ? `${name}’` : `${name}s`
}
