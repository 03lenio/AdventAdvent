// Name für den Gruß des Schneemanns im localStorage merken.
// localStorage kann (z. B. im privaten Modus) fehlen – dann fragt der Schneemann eben jedes Mal.

const KEY = 'advent-name'
export const MAX_NAME = 30

export function loadName() {
  try {
    return (localStorage.getItem(KEY) || '').slice(0, MAX_NAME)
  } catch {
    return ''
  }
}

/** @param {string} name leer = Namen vergessen */
export function saveName(name) {
  try {
    if (name) localStorage.setItem(KEY, name)
    else localStorage.removeItem(KEY)
  } catch {
    /* egal */
  }
}
