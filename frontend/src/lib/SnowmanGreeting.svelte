<script>
  /**
   * Klick auf den Schneemann: Er hüpft und wünscht in einer Sprechblase frohe Weihnachten.
   * Kennt er den Namen noch nicht, fragt er in der Sprechblase danach (gespeichert im localStorage).
   */
  import { backOut } from 'svelte/easing'
  import { scale } from 'svelte/transition'
  import { onBackground, reducedMotion, within } from './background.js'
  import { loadName, MAX_NAME, saveName } from './name.js'

  /** @type {{ snowman?: HTMLElement }} */
  let { snowman } = $props()

  /** @type {'greet' | 'ask' | null} */
  let mode = $state(null)
  let name = $state(loadName())
  let draft = $state('')
  let position = $state({ left: 0, bottom: 0 })
  /** @type {HTMLElement | undefined} */
  let bubble = $state()
  let timer = 0

  /** @param {'greet' | 'ask' | null} next */
  function show(next) {
    mode = next
    clearTimeout(timer)
    if (next === 'greet') timer = setTimeout(() => (mode = null), 6000)
  }

  function ask() {
    draft = name
    show('ask')
  }

  function hop() {
    if (!snowman || reducedMotion()) return
    snowman.animate(
      [
        { transform: 'none' },
        { transform: 'translateY(-9%) rotate(-4deg)', offset: 0.35 },
        { transform: 'translateY(0) rotate(3deg)', offset: 0.7 },
        { transform: 'none' },
      ],
      { duration: 550, easing: 'ease-out' },
    )
  }

  /** @param {MouseEvent} e */
  function onclick(e) {
    if (snowman && within(e, snowman) && onBackground(e)) {
      const r = snowman.getBoundingClientRect()
      // Sprechblase rechts über dem Kopf, Spitze zeigt auf den Hut
      position = { left: r.left + r.width * 0.55, bottom: window.innerHeight - r.top - r.height * 0.06 }
      hop()
      if (name) show('greet')
      else if (mode !== 'ask') ask()
      return
    }
    // Klick daneben schließt die Sprechblase. composedPath statt contains: Der angeklickte Knopf
    // kann beim Umschalten schon aus dem DOM verschwunden sein.
    if (mode && bubble && !e.composedPath().includes(bubble)) show(null)
  }

  /** @param {KeyboardEvent} e */
  function onkeydown(e) {
    if (e.key === 'Escape' && mode) show(null)
  }

  /** @param {SubmitEvent} e */
  function submit(e) {
    e.preventDefault()
    name = draft.trim().slice(0, MAX_NAME)
    saveName(name)
    show(name ? 'greet' : null)
  }

  /** Eingabefeld beim Öffnen fokussieren */
  function focus(/** @type {HTMLInputElement} */ input) {
    input.focus()
  }
</script>

<svelte:window {onclick} {onkeydown} />

{#if mode}
  <div
    class="pointer-events-none fixed z-40 origin-bottom-left"
    style:left="{position.left}px"
    style:bottom="{position.bottom}px"
    transition:scale={{ start: 0.4, duration: 300, easing: backOut }}
  >
    <div
      bind:this={bubble}
      aria-live="polite"
      class="pointer-events-auto relative mb-4 w-max rounded-[1.4rem] border-[2.5px] border-ink bg-white px-4 py-2 font-display text-lg leading-snug shadow-lg shadow-ink/20 sm:text-xl"
      style:max-width="calc(100vw - {position.left}px - 12px)"
    >
      {#if mode === 'ask'}
        <form class="grid gap-2 py-1" onsubmit={submit}>
          <label for="snowman-name">Hallo! Wie heißt du?</label>
          <div class="flex gap-2">
            <input
              id="snowman-name"
              class="field w-40 py-1 font-sans text-base"
              bind:value={draft}
              maxlength={MAX_NAME}
              autocomplete="given-name"
              use:focus
            />
            <button class="btn px-4 py-1 font-sans text-base" type="submit">OK</button>
          </div>
        </form>
      {:else}
        Frohe Weihnachten
        <button
          type="button"
          class="cursor-pointer text-berry decoration-2 underline-offset-4 hover:underline"
          title="Name ändern"
          onclick={ask}>{name}!</button
        >
      {/if}

      <!-- Spitze der Sprechblase, deckt das Stück Rahmen darüber ab -->
      <svg class="absolute top-[calc(100%-3px)] left-2 w-6" viewBox="0 0 24 20" aria-hidden="true">
        <polygon points="3,0 20,0 5,18" fill="#fff" />
        <polyline
          points="3.5,1.2 5,18 19.5,1.2"
          fill="none"
          stroke="var(--color-ink)"
          stroke-width="2.5"
          stroke-linejoin="round"
          stroke-linecap="round"
        />
      </svg>
    </div>
  </div>
{/if}
