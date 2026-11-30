// Geöffnete Türchen pro Jahr im localStorage merken.
// localStorage kann (z. B. im privaten Modus) fehlen – dann eben ohne Gedächtnis.

const key = (/** @type {number} */ year) => `advent-opened-${year}`

/** @param {number} year @returns {number[]} */
export function loadOpened(year) {
  try {
    const value = JSON.parse(localStorage.getItem(key(year)) || '[]')
    return Array.isArray(value) ? value.filter(Number.isInteger) : []
  } catch {
    return []
  }
}

/** @param {number} year @param {Iterable<number>} days */
export function saveOpened(year, days) {
  try {
    localStorage.setItem(key(year), JSON.stringify([...days]))
  } catch {
    /* egal */
  }
}
