<script>
  import { onMount } from 'svelte'
  import { SvelteSet } from 'svelte/reactivity'
  import { api } from '../lib/api.js'
  import Door from '../lib/Door.svelte'
  import LoginForm from '../lib/LoginForm.svelte'
  import { possessive, visitor } from '../lib/name.svelte.js'
  import { loadOpened, saveOpened } from '../lib/opened.js'
  import RewardModal from '../lib/RewardModal.svelte'
  import Toast from '../lib/Toast.svelte'
  import { createToast } from '../lib/toast.svelte.js'

  /** @typedef {{ day: number, unlocked: boolean, daysUntil: number }} DoorInfo */

  /**
   * preview = Testmodus für Admins: alle Türchen offen, nichts wird im Browser gemerkt.
   * @type {{ preview?: boolean }}
   */
  let { preview = false } = $props()
  const base = $derived(preview ? '/admin' : '')

  let status = $state('loading') // loading | login | ready | error
  let year = $state(0)
  /** @type {DoorInfo[]} */
  let doors = $state([])
  const opened = new SvelteSet()
  /** @type {any} */
  let reward = $state(null)
  const toast = createToast()

  // Baumform: 1 Kugel oben, dann 2 … 6, unten ein Stamm aus 3 Kugeln (= 24).
  const ROWS = [1, 2, 3, 4, 5, 6, 3]
  /** @type {('sage' | 'berry' | 'pine' | 'coral')[]} Farbe je Position, von oben nach unten */
  // prettier-ignore
  const PALETTE = [
    'sage',
    'berry', 'pine',
    'coral', 'sage', 'berry',
    'berry', 'sage', 'coral', 'pine',
    'sage', 'pine', 'coral', 'berry', 'sage',
    'coral', 'berry', 'sage', 'pine', 'coral', 'berry',
    'coral', 'berry', 'sage',
  ]
  const rows = $derived.by(() => {
    const result = []
    let i = 0
    for (const n of ROWS) {
      result.push(doors.slice(i, i + n).map((door, k) => ({ door, color: PALETTE[i + k] })))
      i += n
    }
    return result
  })

  const isOpen = (/** @type {DoorInfo} */ d) => d.unlocked && opened.has(d.day)
  const openCount = $derived(doors.filter(isOpen).length)
  const unlockedCount = $derived(doors.filter((d) => d.unlocked).length)

  async function load() {
    status = 'loading'
    try {
      const data = await api(`${base}/calendar`)
      year = data.year
      doors = data.doors
      if (!preview) for (const day of loadOpened(year)) opened.add(day)
      status = 'ready'
    } catch (/** @type {any} */ err) {
      status = preview && err.status === 401 ? 'login' : 'error'
    }
  }

  onMount(load)

  /** @param {DoorInfo} door */
  async function openDoor(door) {
    if (!door.unlocked) {
      const n = door.daysUntil
      toast.show(n === 1 ? 'Noch 1 Tag Geduld!' : `Noch ${n} Tage Geduld!`)
      return false
    }
    try {
      const data = await api(`${base}/door/${door.day}`)
      if (opened.has(door.day)) {
        reward = data
      } else {
        opened.add(door.day)
        if (!preview) saveOpened(year, opened)
        setTimeout(() => (reward = data), 650) // Tür erst aufschwingen lassen
      }
      return true
    } catch (/** @type {any} */ err) {
      if (preview && err.status === 401) {
        status = 'login'
        return false
      }
      toast.show('Das Türchen klemmt. Versuch es gleich nochmal.', 'error')
      return false
    }
  }
</script>

<svelte:head>
  {#if preview}<title>Testmodus – Adventskalender</title>{/if}
</svelte:head>

{#if status === 'login'}
  <LoginForm onlogin={load} />
{:else}
  {#if preview}
    <div
      class="mb-2 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-dashed border-coral/60 bg-coral/10 px-4 py-3 text-sm"
    >
      <p>
        <strong class="text-berry">Testmodus</strong> · nur für Admins. Alle Türchen sind klickbar, nichts wird im
        Browser gespeichert.
      </p>
      <div class="flex gap-2">
        <button
          class="btn btn-ghost px-3 py-1.5 text-sm"
          type="button"
          disabled={opened.size === 0}
          onclick={() => opened.clear()}>Alle schließen</button
        >
        <a class="btn btn-ghost px-3 py-1.5 text-sm" href="/admin">← Admin</a>
      </div>
    </div>
  {/if}

  <header class="mt-4 mb-6 text-center">
    <h1 class="font-display text-4xl sm:text-5xl">
      {#if visitor.name}{`${possessive(visitor.name)} `}{/if}Adventskalender{#if year}&nbsp;<span
          class="text-berry">{year}</span
        >{/if}
    </h1>
    <p class="mt-2 text-muted">
      {#if status === 'ready' && unlockedCount > 0}
        {openCount} von {unlockedCount} offenen Türchen entdeckt
      {:else}
        Jeden Tag ein Türchen. Nicht schummeln!
      {/if}
    </p>
  </header>

  {#if status === 'loading'}
    <p class="text-center text-muted">Lade Kalender …</p>
  {:else if status === 'error'}
    <p class="text-center text-muted">
      Der Kalender konnte nicht geladen werden.
      <button class="text-berry underline" onclick={load}>Nochmal versuchen</button>
    </p>
  {:else}
    <!-- --d = Kugeldurchmesser: passt sich Breite und Höhe des Fensters an -->
    <section
      class="flex flex-col items-center gap-(--gap) [--d:clamp(2.5rem,min(calc((100vw-2rem)/7),calc((100svh-15rem)/8.5)),4.75rem)] [--gap:calc(var(--d)*0.12)]"
      aria-label="Adventskalender-Baum"
    >
      <svg class="mb-[calc(var(--d)*-0.05)] size-[calc(var(--d)*0.8)] text-coral" viewBox="0 0 24 24" aria-hidden="true">
        <path
          fill="currentColor"
          d="M12 1.8l2.9 6.6 7.2.6-5.5 4.7 1.7 7-6.3-3.8-6.3 3.8 1.7-7L1.9 9l7.2-.6z"
        />
      </svg>
      {#each rows as row, r (r)}
        <div class="flex gap-(--gap)">
          {#each row as { door, color } (door.day)}
            <Door {door} {color} open={isOpen(door)} onopen={openDoor} />
          {/each}
        </div>
      {/each}
    </section>
  {/if}
{/if}

<RewardModal {reward} onclose={() => (reward = null)} />
<Toast {toast} />
