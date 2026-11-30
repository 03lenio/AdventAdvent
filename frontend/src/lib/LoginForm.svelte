<script>
  import { api } from './api.js'

  /** @type {{ onlogin: () => void }} */
  let { onlogin } = $props()

  let username = $state('')
  let password = $state('')
  let error = $state('')
  let busy = $state(false)

  /** @param {SubmitEvent} e */
  async function submit(e) {
    e.preventDefault()
    busy = true
    error = ''
    try {
      await api('/login', { method: 'POST', body: { username, password } })
      onlogin()
    } catch (/** @type {any} */ err) {
      error = err.status === 401 ? 'Benutzername oder Passwort falsch.' : 'Login fehlgeschlagen.'
      password = ''
    } finally {
      busy = false
    }
  }
</script>

<section class="mx-auto mt-16 max-w-sm rounded-2xl bg-card p-6 shadow-xl shadow-ink/15">
  <h1 class="mb-5 font-display text-2xl text-berry">Admin-Login</h1>
  <form class="grid gap-4" onsubmit={submit}>
    <label class="label">
      Benutzername
      <!-- svelte-ignore a11y_autofocus -->
      <input class="field" bind:value={username} autocomplete="username" required autofocus />
    </label>
    <label class="label">
      Passwort
      <input class="field" type="password" bind:value={password} autocomplete="current-password" required />
    </label>
    {#if error}
      <p class="rounded-lg border-l-4 border-berry bg-paper px-3 py-2 text-sm">{error}</p>
    {/if}
    <button class="btn" type="submit" disabled={busy}>{busy ? 'Moment …' : 'Einloggen'}</button>
  </form>
  <p class="mt-5 text-center text-sm"><a class="text-berry hover:underline" href="/">← Zum Kalender</a></p>
</section>
