<script>
  /**
   * label ersetzt die Datumszeile, z. B. beim Bonus aus der Hütte.
   * @typedef {{ day?: number, label?: string, title: string, content: string, link: string }} Reward
   * @type {{ reward: Reward | null, onclose: () => void }}
   */
  let { reward, onclose } = $props()

  /** @type {HTMLDialogElement | undefined} */
  let dialog = $state()

  $effect(() => {
    if (reward && dialog && !dialog.open) dialog.showModal()
  })

  const safeLink = $derived(reward?.link && /^https?:\/\//.test(reward.link) ? reward.link : '')
</script>

<!-- Native <dialog>: Fokus-Falle und Escape gibt es gratis -->
<dialog
  bind:this={dialog}
  {onclose}
  onclick={(e) => e.target === dialog && dialog.close()}
  class="m-auto w-[min(440px,calc(100%-32px))] rounded-2xl bg-card text-ink shadow-2xl shadow-ink/15 backdrop:bg-ink/40 backdrop:backdrop-blur-sm open:animate-pop"
>
  {#if reward}
    <article class="px-6 pt-7 pb-5 text-center">
      <p class="text-sm font-semibold tracking-widest text-berry uppercase">
        {reward.label ?? `${reward.day}. Dezember`}
      </p>
      <h2 class="mt-1.5 mb-3 font-display text-3xl">{reward.title || 'Überraschung!'}</h2>
      <p class="mb-6 whitespace-pre-line">
        {reward.content || (reward.title ? '' : 'Hier ist noch nichts hinterlegt.')}
      </p>
      <div class="flex flex-wrap justify-center gap-2">
        {#if safeLink}
          <a class="btn" href={safeLink} target="_blank" rel="noopener noreferrer">Zum Link ↗</a>
        {/if}
        <button class="btn btn-ghost" type="button" onclick={() => dialog?.close()}>Schließen</button>
      </div>
    </article>
  {/if}
</dialog>
