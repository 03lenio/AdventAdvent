<script>
  /**
   * Bonus-Belohnungen im Hintergrund: Klick auf Hüttentür, Geschenke oder den fliegenden Weihnachtsmann
   * spielt eine kleine Animation und zeigt dann den Bonus (Inhalt im Admin pflegbar).
   * Pro Tag lässt sich ein neuer Bonus öffnen, schon geöffnete jederzeit wieder (prüft das Backend).
   */
  import { api } from './api.js'
  import { onBackground, reducedMotion, within } from './background.js'
  import { BONUS_SPOTS } from './bonus.js'
  import RewardModal from './RewardModal.svelte'
  import Toast from './Toast.svelte'
  import { createToast } from './toast.svelte.js'

  /**
   * @type {{ door?: SVGGElement, gifts?: HTMLElement, sleigh?: HTMLElement, doorOpen?: boolean }}
   */
  let { door, gifts, sleigh, doorOpen = $bindable(false) } = $props()

  /** @typedef {{ id: number, kind: 'confetti' | 'drop' | 'hoho', x: number, y: number, style?: string }} Effect */

  /** @type {any} */
  let reward = $state(null)
  /** @type {Effect[]} */
  let effects = $state([])
  let busy = false
  let nextId = 0
  const toast = createToast(3500)

  const CONFETTI_COLORS = ['#d9372b', '#f2b631', '#2f9e5f', '#3b82d6', '#fff', '#c2705b']
  const wait = (/** @type {number} */ ms) => new Promise((resolve) => setTimeout(resolve, ms))

  /** @param {Omit<Effect, 'id'>} effect */
  const addEffect = (effect) => effects.push({ id: nextId++, ...effect })
  const removeEffect = (/** @type {number} */ id) => (effects = effects.filter((fx) => fx.id !== id))

  /** Animationen je Ort; Rückgabe = wie lange bis zum Dialog (ms) */
  const PLAY = {
    cabin() {
      doorOpen = true
      return 650
    },

    gifts() {
      if (!gifts) return 0
      gifts.animate(
        [
          { transform: 'none' },
          { transform: 'translateY(-12%) rotate(-6deg)', offset: 0.25 },
          { transform: 'translateY(0) rotate(5deg)', offset: 0.5 },
          { transform: 'translateY(-5%) rotate(-3deg)', offset: 0.75 },
          { transform: 'none' },
        ],
        { duration: 600, easing: 'ease-out' },
      )
      // Konfetti fliegt aus dem Stapel
      const r = gifts.getBoundingClientRect()
      for (let i = 0; i < 28; i++) {
        const angle = -Math.PI / 2 + (Math.random() - 0.5) * 2.2
        const speed = 70 + Math.random() * 110
        addEffect({
          kind: 'confetti',
          x: r.left + r.width * (0.3 + Math.random() * 0.4),
          y: r.top + r.height * 0.4,
          style: [
            `--dx: ${Math.cos(angle) * speed}px`,
            `--dy: ${Math.sin(angle) * speed}px`,
            `--rot: ${(Math.random() - 0.5) * 900}deg`,
            `--delay: ${Math.random() * 120 + 150}ms`,
            `background: ${CONFETTI_COLORS[i % CONFETTI_COLORS.length]}`,
            i % 3 ? '' : 'border-radius: 50%',
          ].join(';'),
        })
      }
      return 950
    },

    santa() {
      if (!sleigh) return 0
      const r = sleigh.getBoundingClientRect()
      // „Ho ho ho!“ über dem Weihnachtsmann, ein Geschenk fällt aus dem Sack
      addEffect({ kind: 'hoho', x: r.left + r.width * 0.2, y: r.top + r.height * 0.05 })
      addEffect({ kind: 'drop', x: r.left + r.width * 0.09, y: r.top + r.height * 0.45 })
      return 1100
    },
  }

  /** @param {MouseEvent} e */
  async function onclick(e) {
    if (busy) return
    /** @type {import('./bonus.js').BonusKey | undefined} */
    const key = within(e, sleigh) ? 'santa' : within(e, gifts) ? 'gifts' : within(e, door, 36) ? 'cabin' : undefined
    if (!key || !onBackground(e)) return

    busy = true
    // Erst fragen, dann animieren – sonst gäbe es Konfetti für einen gesperrten Bonus.
    let data
    try {
      data = await api(`/bonus/${key}`)
    } catch (/** @type {any} */ err) {
      busy = false
      if (err?.data?.error === 'daily_limit') {
        toast.show('Für heute hast du deinen Bonus schon gefunden – morgen wartet der nächste!')
      } else {
        toast.show('Da klemmt was. Versuch es gleich nochmal.', 'error')
      }
      return
    }
    const delay = reducedMotion() ? 0 : PLAY[key]()
    if (reducedMotion() && key === 'cabin') doorOpen = true
    await wait(delay)
    reward = { ...data, label: BONUS_SPOTS[key].label }
  }

  function onclose() {
    reward = null
    doorOpen = false
    busy = false
  }
</script>

<svelte:window {onclick} />

<div class="pointer-events-none fixed inset-0 z-30 overflow-hidden" aria-hidden="true">
  {#each effects as fx (fx.id)}
    {#if fx.kind === 'confetti'}
      <span
        class="confetti absolute h-2.5 w-1.5"
        style="left: {fx.x}px; top: {fx.y}px; {fx.style}"
        onanimationend={() => removeEffect(fx.id)}
      ></span>
    {:else if fx.kind === 'drop'}
      <svg
        class="drop absolute w-7"
        style="left: {fx.x}px; top: {fx.y}px"
        viewBox="0 0 30 30"
        onanimationend={() => removeEffect(fx.id)}
      >
        <rect x="2" y="9" width="26" height="19" rx="2" fill="#b2372b" />
        <rect x="0" y="6" width="30" height="6" rx="2" fill="#922b21" />
        <path d="M15 6v22" stroke="#f2d48a" stroke-width="4" />
        <path d="M15 6c-9-1-8-8 0 0 8-8 9-1 0 0" fill="none" stroke="#f2d48a" stroke-width="2.5" />
      </svg>
    {:else}
      <span
        class="hoho absolute font-display text-2xl whitespace-nowrap text-berry"
        style="left: {fx.x}px; top: {fx.y}px"
        onanimationend={() => removeEffect(fx.id)}>Ho ho ho!</span
      >
    {/if}
  {/each}
</div>

<RewardModal {reward} {onclose} />
<Toast {toast} />

<style>
  .confetti {
    opacity: 0;
    animation: burst 1.1s cubic-bezier(0.2, 0.7, 0.4, 1) var(--delay) forwards;
  }

  @keyframes burst {
    0% {
      opacity: 1;
      transform: translate(0, 0) rotate(0);
    }
    55% {
      opacity: 1;
      transform: translate(calc(var(--dx) * 0.85), var(--dy)) rotate(calc(var(--rot) * 0.6));
    }
    100% {
      opacity: 0;
      transform: translate(var(--dx), calc(var(--dy) + 70px)) rotate(var(--rot));
    }
  }

  /* Geschenk fällt mit leichtem Trudeln aus dem Schlitten */
  .drop {
    animation: drop 1.2s cubic-bezier(0.5, 0, 0.8, 0.6) forwards;
  }

  @keyframes drop {
    0% {
      transform: translate(-50%, 0) rotate(0) scale(0.6);
    }
    15% {
      transform: translate(-50%, -12px) rotate(-15deg) scale(1);
    }
    100% {
      opacity: 0.2;
      transform: translate(calc(-50% - 40px), 34svh) rotate(-260deg) scale(1);
    }
  }

  .hoho {
    paint-order: stroke;
    -webkit-text-stroke: 5px #fff;
    animation: hoho 1.4s ease-out forwards;
  }

  @keyframes hoho {
    0% {
      opacity: 0;
      transform: translate(-50%, 0) scale(0.5) rotate(-8deg);
    }
    20% {
      opacity: 1;
      transform: translate(-50%, -14px) scale(1.1) rotate(-4deg);
    }
    75% {
      opacity: 1;
      transform: translate(-50%, -30px) scale(1) rotate(-4deg);
    }
    100% {
      opacity: 0;
      transform: translate(-50%, -44px) scale(1) rotate(-4deg);
    }
  }
</style>
