<script>
  /**
   * Ein Türchen als Kugel am Baum. Die Größe kommt über die CSS-Variable --d vom Baum.
   * @typedef {{ day: number, unlocked: boolean, daysUntil: number }} DoorInfo
   * @typedef {'sage' | 'berry' | 'pine' | 'coral'} Color
   * @type {{ door: DoorInfo, open?: boolean, color?: Color, onopen: (door: DoorInfo) => Promise<boolean> }}
   */
  let { door, open = false, color = 'berry', onopen } = $props()

  // Vollständige Klassennamen, damit Tailwind sie findet.
  const COLORS = {
    sage: { fill: 'bg-sage', ring: 'ring-sage', text: 'text-sage' },
    berry: { fill: 'bg-berry', ring: 'ring-berry', text: 'text-berry' },
    pine: { fill: 'bg-pine', ring: 'ring-pine', text: 'text-pine' },
    coral: { fill: 'bg-coral', ring: 'ring-coral', text: 'text-coral' },
  }
  const c = $derived(COLORS[color])

  let shaking = $state(false)

  async function handleClick() {
    const ok = await onopen(door)
    if (!ok) {
      // Klasse kurz entfernen, damit die Animation neu startet
      shaking = false
      requestAnimationFrame(() => (shaking = true))
    }
  }
</script>

<button
  type="button"
  onclick={handleClick}
  onanimationend={(e) => e.target === e.currentTarget && (shaking = false)}
  aria-label="Türchen {door.day}{open ? ', geöffnet' : door.unlocked ? '' : ', noch verschlossen'}"
  class={[
    'group relative size-(--d) shrink-0 cursor-pointer rounded-full perspective-[600px]',
    'focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-ink',
    shaking && 'animate-shake',
  ]}
>
  <!-- Darf schon geöffnet werden: sanft pulsierender Ring -->
  {#if door.unlocked && !open}
    <span
      class={['absolute -inset-1 rounded-full ring-2 animate-beckon motion-reduce:animate-none', c.ring]}
      aria-hidden="true"
    ></span>
  {/if}

  <span
    class={[
      'absolute inset-0 transform-3d transition-transform duration-700 ease-[cubic-bezier(0.3,0.7,0.3,1)] motion-reduce:duration-0',
      open && 'rotate-y-180',
      door.unlocked && !open && 'group-hover:-translate-y-0.5 group-hover:scale-105',
    ]}
  >
    <!-- Vorderseite: farbige Kugel -->
    <span
      class={[
        'absolute inset-0 grid place-items-center rounded-full shadow-[0_2px_4px_rgb(0_0_0/0.18)] backface-hidden',
        c.fill,
      ]}
    >
      <span class="font-display text-[calc(var(--d)*0.42)] leading-none text-cream">{door.day}</span>
    </span>

    <!-- Rückseite: geöffnet -->
    <span
      class={[
        'absolute inset-0 grid place-items-center rounded-full bg-card ring-3 ring-inset rotate-y-180 backface-hidden',
        c.ring,
      ]}
    >
      <span class="font-display text-[calc(var(--d)*0.42)] leading-none text-ink">{door.day}</span>
      <span class={['absolute top-[12%] text-[calc(var(--d)*0.16)] leading-none', c.text]} aria-hidden="true">★</span>
    </span>
  </span>
</button>
