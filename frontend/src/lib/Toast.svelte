<script>
  import { fly } from 'svelte/transition'

  /** @type {{ toast: { message: string, tone: string } }} */
  let { toast } = $props()
</script>

<div class="pointer-events-none fixed inset-x-0 bottom-6 z-50 flex justify-center px-4" role="status">
  {#if toast.message}
    <p
      transition:fly={{ y: 20, duration: 200 }}
      class={[
        'rounded-full bg-card px-5 py-2.5 shadow-xl shadow-ink/15 ring-1',
        toast.tone === 'success' && 'ring-sage',
        toast.tone === 'error' && 'ring-berry',
        toast.tone === 'info' && 'ring-ink/10',
      ]}
    >
      {toast.message}
    </p>
  {/if}
</div>
