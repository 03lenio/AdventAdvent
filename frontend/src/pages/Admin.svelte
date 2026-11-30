<script>
  import { onMount } from 'svelte'
  import { api } from '../lib/api.js'
  import { BONUS_KEYS, BONUS_SPOTS } from '../lib/bonus.js'
  import LoginForm from '../lib/LoginForm.svelte'
  import Toast from '../lib/Toast.svelte'
  import { createToast } from '../lib/toast.svelte.js'

  /** @typedef {{ title: string, content: string, link: string }} Content */
  /** @typedef {Content & { day: number, unlocked: boolean }} Row */

  let status = $state('loading') // loading | login | ready | error
  let year = $state(0)
  /** @type {Row[]} */
  let rewards = $state([])
  /** @type {Partial<Record<import('../lib/bonus.js').BonusKey, Content>>} Bonus-Belohnungen im Hintergrund */
  let bonuses = $state({})
  let savedSnapshot = $state('')
  let saving = $state(false)
  /** @type {HTMLFormElement | undefined} */
  let form = $state()
  const toast = createToast()

  /** Nur die Felder, die gespeichert werden */
  const body = () => ({
    rewards: rewards.map(({ day, title, content, link }) => ({ day, title, content, link })),
    bonuses: Object.fromEntries(
      Object.entries(bonuses).map(([key, { title, content, link }]) => [key, { title, content, link }]),
    ),
  })

  const dirty = $derived(status === 'ready' && JSON.stringify(body()) !== savedSnapshot)
  const filled = $derived(rewards.filter((r) => r.title.trim() || r.content.trim()).length)

  onMount(async () => {
    try {
      const { admin } = await api('/session')
      if (admin) await load()
      else status = 'login'
    } catch {
      status = 'error'
    }
  })

  /** @param {{ year: number, rewards: Row[], bonuses: typeof bonuses }} data */
  function apply(data) {
    year = data.year
    rewards = data.rewards
    bonuses = data.bonuses
    savedSnapshot = JSON.stringify(body())
  }

  async function load() {
    apply(await api('/admin/rewards'))
    status = 'ready'
  }

  /** @param {SubmitEvent} [e] */
  async function save(e) {
    e?.preventDefault()
    saving = true
    try {
      apply(await api('/admin/rewards', { method: 'PUT', body: body() }))
      toast.show('Gespeichert!', 'success')
    } catch (/** @type {any} */ err) {
      if (err.status === 401) {
        status = 'login'
        toast.show('Sitzung abgelaufen – bitte neu einloggen.', 'error')
      } else {
        toast.show('Speichern fehlgeschlagen.', 'error')
      }
    } finally {
      saving = false
    }
  }

  async function logout() {
    await api('/logout', { method: 'POST' }).catch(() => {})
    window.location.href = '/'
  }

  /** @param {KeyboardEvent} e */
  function onkeydown(e) {
    if ((e.ctrlKey || e.metaKey) && e.key === 's' && status === 'ready') {
      e.preventDefault()
      form?.requestSubmit()
    }
  }

  /** @param {BeforeUnloadEvent} e */
  function onbeforeunload(e) {
    if (dirty) e.preventDefault()
  }
</script>

<svelte:window {onkeydown} {onbeforeunload} />

{#snippet fields(/** @type {Content} */ r, /** @type {string} */ placeholder)}
  <label class="label">
    Titel
    <input class="field" bind:value={r.title} maxlength="200" {placeholder} />
  </label>
  <label class="label">
    Inhalt
    <textarea
      class="field resize-y"
      rows="3"
      bind:value={r.content}
      maxlength="5000"
      placeholder="Was steckt hinter dem Türchen?"
    ></textarea>
  </label>
  <label class="label">
    Link (optional)
    <input class="field" type="url" bind:value={r.link} maxlength="2000" placeholder="https://…" />
  </label>
{/snippet}
<svelte:head><title>Admin – Adventskalender</title></svelte:head>

{#if status === 'loading'}
  <p class="mt-16 text-center text-muted">Lade …</p>
{:else if status === 'error'}
  <p class="mt-16 text-center text-muted">Backend nicht erreichbar.</p>
{:else if status === 'login'}
  <LoginForm onlogin={load} />
{:else}
  <header class="mb-6 flex flex-wrap items-center justify-between gap-3">
    <div>
      <h1 class="font-display text-3xl text-berry">Türchen {year}</h1>
      <p class="text-sm text-muted">{filled} von 24 befüllt</p>
    </div>
    <div class="flex flex-wrap gap-2">
      <a class="btn btn-ghost" href="/admin/test" title="Alle Türchen klickbar, nur für Admins">Testmodus</a>
      <a class="btn btn-ghost" href="/">Zum Kalender</a>
      <button class="btn btn-ghost" type="button" onclick={logout}>Logout</button>
    </div>
  </header>

  <form bind:this={form} onsubmit={save}>
    <div class="grid grid-cols-[repeat(auto-fill,minmax(280px,1fr))] gap-4">
      {#each rewards as r (r.day)}
        {@const isFilled = r.title.trim() || r.content.trim()}
        <fieldset
          class={[
            'grid gap-3 rounded-xl bg-card p-5 shadow-lg shadow-ink/15 ring-1 transition-colors',
            isFilled ? 'ring-sage' : 'ring-ink/10',
          ]}
        >
          <legend class="contents">
            <span class="flex items-center gap-2 font-display text-lg font-bold text-berry">
              Tag {r.day}
              {#if r.unlocked}
                <span class="rounded-full bg-sage px-2 py-0.5 font-sans text-xs font-semibold text-cream">offen</span>
              {/if}
            </span>
          </legend>
          {@render fields(r, 'z. B. Kinogutschein')}
        </fieldset>
      {/each}

      {#each BONUS_KEYS as key (key)}
        {@const bonus = bonuses[key]}
        {#if bonus}
          <fieldset
            class="grid gap-3 rounded-xl border-2 border-dashed border-coral/60 bg-card p-5 shadow-lg shadow-ink/15"
          >
            <legend class="contents">
              <span class="font-display text-lg font-bold text-berry">{BONUS_SPOTS[key].label}</span>
              <span class="block text-sm text-muted">{BONUS_SPOTS[key].where} Jederzeit offen.</span>
            </legend>
            {@render fields(bonus, 'z. B. Extra-Überraschung')}
          </fieldset>
        {/if}
      {/each}
    </div>

    <div
      class="sticky bottom-0 mt-6 flex items-center justify-end gap-4 bg-linear-to-b from-transparent to-paper to-40% py-4"
    >
      {#if dirty}<span class="text-sm text-muted">Ungespeicherte Änderungen</span>{/if}
      <button class="btn" type="submit" disabled={saving || !dirty}>
        {saving ? 'Speichere …' : 'Alles speichern'}
      </button>
    </div>
  </form>
{/if}

<Toast {toast} />
