// Bonus-Belohnungen hinter klickbaren Dingen im Hintergrund (Schlüssel wie BONUS_KEYS im Backend).

/** @typedef {'cabin' | 'gifts' | 'santa'} BonusKey */

/** @type {Record<BonusKey, { label: string, where: string }>} label = Zeile über dem Titel im Dialog */
export const BONUS_SPOTS = {
  cabin: { label: 'Bonus aus der Hütte', where: 'Klick auf die Tür der Hütte im Hintergrund.' },
  gifts: { label: 'Bonus vom Geschenkestapel', where: 'Klick auf die Geschenke neben der großen Tanne.' },
  santa: { label: 'Bonus vom Weihnachtsmann', where: 'Klick auf den Schlitten, wenn er über den Himmel fliegt.' },
}

/** @type {BonusKey[]} */
export const BONUS_KEYS = ['cabin', 'gifts', 'santa']
