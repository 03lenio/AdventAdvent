/**
 * Kurzlebige Hinweis-Meldung.
 * @param {number} [duration]
 */
export function createToast(duration = 2500) {
  let message = $state('')
  let tone = $state('info')
  /** @type {ReturnType<typeof setTimeout> | undefined} */
  let timer

  return {
    get message() {
      return message
    },
    get tone() {
      return tone
    },
    /** @param {string} text @param {'info' | 'success' | 'error'} [kind] */
    show(text, kind = 'info') {
      message = text
      tone = kind
      clearTimeout(timer)
      timer = setTimeout(() => (message = ''), duration)
    },
  }
}
