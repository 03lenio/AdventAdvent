<script>
  import Snow from './lib/Snow.svelte'
  import Admin from './pages/Admin.svelte'
  import Calendar from './pages/Calendar.svelte'

  // Nur drei Seiten – dafür braucht es keinen Router.
  const path = window.location.pathname.replace(/\/+$/, '') || '/'
</script>

<Snow />

<main class="mx-auto max-w-5xl px-4 pt-6 pb-16">
  {#if path === '/admin'}
    <Admin />
  {:else if path === '/admin/test'}
    <Calendar preview />
  {:else}
    <Calendar />
  {/if}
</main>
