<script>
  /**
   * Landschaft am unteren Rand: Berge, zwei Schneehügel und alles, was darauf steht.
   * Die Höhe jedes Objekts wird aus der Hügellinie berechnet, damit nichts schwebt.
   *
   * @typedef {[number, number]} Point
   * @typedef {[Point, Point, Point, Point]} Curve kubische Bézierkurve
   * @typedef {{ kind: string, x: number, depth: number, size: string }} Item
   *   x = Position in % der Breite, depth = Abstand unterhalb der Hügelkante
   */

  /**
   * snowman, cabinDoor, gifts = Elemente für die Klicks (Sprechblase, Bonus); cabinOpen = Hüttentür steht offen
   * @type {{ snowman?: HTMLElement, cabinDoor?: SVGGElement, gifts?: HTMLElement, cabinOpen?: boolean }}
   */
  let { snowman = $bindable(), cabinDoor = $bindable(), gifts = $bindable(), cabinOpen = false } = $props()

  /** @type {Curve[]} Hügellinien im viewBox 1440 × 180 */
  const BACK = [
    [[0, 70], [180, 20], [340, 25], [520, 62]],
    [[520, 62], [700, 99], [860, 107], [1040, 67]],
    [[1040, 67], [1220, 27], [1330, 32], [1440, 62]],
  ]
  /** @type {Curve[]} */
  const FRONT = [
    [[0, 112], [200, 77], [380, 92], [600, 120]],
    [[600, 120], [820, 148], [1020, 138], [1160, 106]],
    [[1160, 106], [1300, 74], [1370, 84], [1440, 100]],
  ]

  /** @param {Curve[]} ridge */
  const outline = (ridge) => `M${ridge[0][0]}${ridge.map(([, a, b, end]) => `C${a} ${b} ${end}`).join('')}V180H0Z`

  /**
   * Höhe der Hügellinie an der Stelle x (per Intervallhalbierung).
   * @param {Curve[]} ridge
   * @param {number} x
   */
  function ridgeY(ridge, x) {
    const curve = ridge.find((c) => x <= c[3][0]) ?? ridge[ridge.length - 1]
    const at = (/** @type {0 | 1} */ i, /** @type {number} */ t) =>
      (1 - t) ** 3 * curve[0][i] +
      3 * (1 - t) ** 2 * t * curve[1][i] +
      3 * (1 - t) * t ** 2 * curve[2][i] +
      t ** 3 * curve[3][i]
    let low = 0
    let high = 1
    for (let n = 0; n < 20; n++) {
      const mid = (low + high) / 2
      if (at(0, mid) < x) low = mid
      else high = mid
    }
    return at(1, low)
  }

  /**
   * @param {Curve[]} ridge
   * @param {Item} item
   */
  function position(ridge, { x, depth }) {
    const y = ridgeY(ridge, (x / 100) * 1440) + depth
    return `left: ${x}%; bottom: max(2px, calc(var(--hill) * ${((180 - y) / 180).toFixed(3)}))`
  }

  // Größen als vollständige Klassennamen, damit Tailwind sie findet
  const FAR = 'w-[clamp(1rem,2.2vw,2.2rem)]'
  const FARTHER = 'w-[clamp(0.8rem,1.6vw,1.6rem)]'

  /** @type {Item[]} auf dem hinteren Hügel */
  const DISTANT = [
    { kind: 'farTree', x: 4, depth: 6, size: FAR },
    { kind: 'farTree', x: 13, depth: 4, size: FAR },
    { kind: 'farTree', x: 15.5, depth: 8, size: FARTHER },
    { kind: 'farTree', x: 23, depth: 5, size: FARTHER },
    { kind: 'farTree', x: 30, depth: 8, size: FAR },
    { kind: 'farTree', x: 32.5, depth: 6, size: FARTHER },
    { kind: 'farTree', x: 45, depth: 6, size: FARTHER },
    { kind: 'farTree', x: 59, depth: 8, size: FARTHER },
    { kind: 'farTree', x: 66, depth: 10, size: FAR },
    { kind: 'cabin', x: 75, depth: 18, size: 'w-[clamp(4.5rem,11vw,10rem)]' },
    { kind: 'farTree', x: 82.5, depth: 12, size: FAR },
    { kind: 'farTree', x: 95, depth: 8, size: FAR },
  ]

  /** @type {Item[]} auf dem vorderen Hügel, von hinten nach vorne */
  const NEAR = [
    { kind: 'pine', x: 1.5, depth: 16, size: 'w-[clamp(3rem,8vw,7rem)]' },
    { kind: 'pine', x: 97.5, depth: 22, size: 'w-[clamp(3rem,8vw,7rem)]' },
    { kind: 'pine', x: 70, depth: 8, size: 'w-[clamp(1.8rem,4vw,3.5rem)]' },
    { kind: 'fence', x: 30, depth: 20, size: 'w-[clamp(4.5rem,13vw,12rem)]' },
    { kind: 'decorated', x: 19, depth: 30, size: 'w-[clamp(2.5rem,6vw,5.5rem)]' },
    { kind: 'lantern', x: 24.5, depth: 38, size: 'w-[clamp(1.2rem,2.8vw,2.6rem)]' },
    { kind: 'decorated', x: 90, depth: 55, size: 'w-[clamp(4.5rem,12vw,10rem)]' },
    { kind: 'candyCane', x: 63, depth: 22, size: 'w-[clamp(0.7rem,1.5vw,1.4rem)]' },
    { kind: 'candyCane', x: 65.5, depth: 28, size: 'w-[clamp(0.6rem,1.3vw,1.2rem)]' },
    { kind: 'snowman', x: 9, depth: 52, size: 'w-[clamp(4.5rem,13vw,10rem)]' },
    { kind: 'gifts', x: 79.5, depth: 50, size: 'w-[clamp(4rem,9vw,8rem)]' },
    { kind: 'footprints', x: 42, depth: 36, size: 'w-[clamp(6rem,16vw,15rem)]' },
  ]
</script>

{#snippet farTree()}
  <svg class="w-full overflow-visible" viewBox="0 0 40 60">
    <rect x="17" y="50" width="6" height="10" fill="#7d6a5c" />
    <path d="M20 2l12 22h-6l10 16h-7l9 14H2l9-14H4l10-16H8z" fill="#7f9c97" />
    <path d="M20 2l6 11-4-2-3 3-2-3-3 2z" fill="#fff" />
  </svg>
{/snippet}

{#snippet tree(/** @type {boolean} */ decorated)}
  <svg class="w-full overflow-visible" viewBox="0 0 100 140">
    <ellipse cx="50" cy="135" rx="38" ry="6" fill="#c9d8e8" />
    <rect x="43" y="118" width="14" height="18" rx="2" fill="#6b4a32" />
    <path d="M50 52L94 122H6z" fill={decorated ? '#2f5a43' : '#5d7f72'} />
    <path d="M50 30L85 90H15z" fill={decorated ? '#356549' : '#678a7c'} />
    <path d="M50 10L76 58H24z" fill={decorated ? '#3d7152' : '#719485'} />
    <!-- Schnee auf Spitze und Zweigen -->
    <path
      d="M50 10L62 32q-6 4-12-1-6 5-12 1zM24 58l8-3-3 6zM76 58l-8-3 3 6zM15 90l10-3-4 7zM85 90l-10-3 4 7zM6 122l11-4-5 8zM94 122l-11-4 5 8z"
      fill="#fff"
    />

    {#if decorated}
      <path d="M35 51q16 11 33 1M27 81q24 17 47 0M19 111q30 18 64-1" fill="none" stroke="#e8c46a" stroke-width="2" />
      <g class="twinkle">
        <circle cx="42" cy="56" r="4" fill="#d9372b" />
        <circle cx="62" cy="86" r="4" fill="#f2b631" />
        <circle cx="30" cy="114" r="4" fill="#3b82d6" />
        <circle cx="72" cy="115" r="4" fill="#d9372b" />
      </g>
      <g class="twinkle" style:animation-delay="-1.4s">
        <circle cx="59" cy="56" r="4" fill="#f2b631" />
        <circle cx="39" cy="87" r="4" fill="#d9372b" />
        <circle cx="52" cy="119" r="4" fill="#f2b631" />
      </g>
      <path d="M50-2l4 9 10 1-7.5 6.5L59 24l-9-5.5L41 24l2.500-9.500L36 8l10-1z" fill="#f2b631" />
    {/if}
  </svg>
{/snippet}

{#snippet cabin()}
  <svg class="w-full overflow-visible" viewBox="0 0 140 110">
    <ellipse cx="70" cy="104" rx="72" ry="8" fill="#cddbea" />

    <!-- Schornstein mit Rauch -->
    <rect x="98" y="22" width="14" height="30" fill="#7d4a3a" />
    <rect x="95" y="19" width="20" height="6" rx="3" fill="#fff" />
    {#each [0, 1, 2] as puff (puff)}
      <circle class="smoke" style:animation-delay="{puff * -1.6}s" cx="105" cy="12" r="7" fill="#fff" />
    {/each}

    <!-- Haus aus Holzbalken -->
    <rect x="18" y="52" width="104" height="52" fill="#9a6844" />
    <path d="M18 65h104M18 78h104M18 91h104" stroke="#7d5236" stroke-width="2" />

    <!-- Verschneites Dach -->
    <path d="M70 14l62 46H8z" fill="#7d4a3a" />
    <path d="M70 10l66 48q-4 8-12 4L70 24 16 62q-8 4-12-4z" fill="#fff" />

    <!-- Tür mit Kranz: schwingt auf, wenn man den Bonus holt -->
    <g bind:this={cabinDoor} class={['door', cabinOpen && 'open']}>
      <rect x="60" y="70" width="22" height="34" fill="#ffd56b" />
      <rect x="63" y="73" width="16" height="31" fill="#ffe8a3" />
      <path class="spill" d="M60 104h22l16 6H44z" fill="#ffd56b" />
      <g class="leaf">
        <rect x="60" y="70" width="22" height="34" rx="2" fill="#5a3826" />
        <circle cx="71" cy="80" r="6" fill="none" stroke="#2f5a43" stroke-width="3.5" />
        <circle cx="71" cy="86" r="2" fill="#d9372b" />
        <circle cx="78" cy="90" r="1.5" fill="#d9a441" />
      </g>
    </g>

    <!-- Warm erleuchtete Fenster -->
    {#each [28, 92] as x (x)}
      <rect {x} y="70" width="20" height="18" rx="2" fill="#ffd56b" stroke="#5a3826" stroke-width="2.5" />
      <path d="M{x + 10} 70v18M{x} 79h20" stroke="#5a3826" stroke-width="1.5" />
      <rect x={x - 2} y="87" width="24" height="4" rx="2" fill="#fff" />
    {/each}
    <circle cx="70" cy="40" r="7" fill="#ffd56b" stroke="#5a3826" stroke-width="2.5" />
  </svg>
{/snippet}

{#snippet snowmanArt()}
  <svg class="w-full overflow-visible" viewBox="0 0 160 210">
    <ellipse cx="80" cy="198" rx="66" ry="10" fill="#c9d8e8" />

    <!-- Arme aus Zweigen -->
    <path
      d="M52 106L14 82m12 8L10 94m16-4l-2-18M108 106l38-28m-12 9l18 2m-18-2l1-18"
      fill="none"
      stroke="#6b4a32"
      stroke-width="4"
      stroke-linecap="round"
    />

    <!-- Körper -->
    <g fill="#fff" stroke="#b9ccdf" stroke-width="2">
      <circle cx="80" cy="158" r="42" />
      <circle cx="80" cy="102" r="31" />
      <circle cx="80" cy="58" r="23" />
    </g>

    <!-- Gesicht und Knöpfe -->
    <g fill="#26302a">
      <circle cx="72" cy="52" r="3" />
      <circle cx="89" cy="52" r="3" />
      <circle cx="68" cy="66" r="1.8" />
      <circle cx="73" cy="70" r="1.8" />
      <circle cx="80" cy="72" r="1.8" />
      <circle cx="87" cy="70" r="1.8" />
      <circle cx="92" cy="66" r="1.8" />
      <circle cx="80" cy="99" r="3.5" />
      <circle cx="80" cy="113" r="3.5" />
      <circle cx="80" cy="142" r="3.5" />
    </g>
    <path d="M79 57l27 6-27 4z" fill="#e07b2f" />

    <!-- Schal -->
    <g fill="none" stroke="#b2372b" stroke-width="10" stroke-linecap="round">
      <path d="M61 77q19 11 38 0" />
      <path d="M94 81l8 28" />
    </g>

    <!-- Hut -->
    <g fill="#1f2b23">
      <rect x="62" y="10" width="36" height="28" rx="3" />
      <rect x="52" y="34" width="56" height="7" rx="3.5" />
    </g>
    <rect x="62" y="27" width="36" height="7" fill="#b2372b" />
  </svg>
{/snippet}

{#snippet giftsArt()}
  <svg class="w-full overflow-visible" viewBox="0 0 130 70">
    <ellipse cx="65" cy="65" rx="64" ry="6" fill="#c9d8e8" />

    <rect x="8" y="26" width="46" height="40" rx="3" fill="#b2372b" />
    <path d="M31 26v40M8 44h46" stroke="#f2d48a" stroke-width="7" />
    <path d="M31 26c-20-2-17-20 0 0 17-20 20-2 0 0" fill="none" stroke="#f2d48a" stroke-width="4" />

    <rect x="58" y="42" width="34" height="24" rx="3" fill="#2f5a43" />
    <path d="M75 42v24" stroke="#f6f0e6" stroke-width="6" />
    <path d="M75 42c-15-1-13-15 0 0 13-15 15-1 0 0" fill="none" stroke="#f6f0e6" stroke-width="3.5" />

    <rect x="96" y="34" width="28" height="32" rx="3" fill="#3f6fa8" />
    <path d="M110 34v32M96 48h28" stroke="#f6f0e6" stroke-width="5" />
    <path d="M110 34c-13-1-11-13 0 0 11-13 13-1 0 0" fill="none" stroke="#f6f0e6" stroke-width="3" />
  </svg>
{/snippet}

{#snippet fence()}
  <svg class="w-full overflow-visible" viewBox="0 0 150 46">
    <path d="M6 22h138M6 34h138" stroke="#8a6043" stroke-width="4" />
    {#each [8, 30, 52, 74, 96, 118, 140] as x (x)}
      <ellipse cx={x + 1} cy="44" rx="8" ry="2.5" fill="#c9d8e8" />
      <rect x={x - 3} y="10" width="8" height="34" rx="2" fill="#9a6844" />
      <ellipse cx={x + 1} cy="11" rx="6" ry="3.5" fill="#fff" />
    {/each}
  </svg>
{/snippet}

{#snippet lantern()}
  <svg class="w-full overflow-visible" viewBox="0 0 40 120">
    <ellipse cx="20" cy="116" rx="16" ry="4" fill="#c9d8e8" />
    <circle class="twinkle" cx="20" cy="28" r="28" fill="#ffd56b" opacity="0.28" />
    <rect x="17" y="40" width="6" height="76" fill="#2f3a34" />
    <path d="M10 18h20l-4 22H14z" fill="#ffd56b" stroke="#2f3a34" stroke-width="3" stroke-linejoin="round" />
    <path d="M6 18L20 6l14 12z" fill="#2f3a34" />
    <path d="M8 15L20 3l12 12q-6-4-12-4t-12 4z" fill="#fff" />
    <path d="M20 46c-12-8-16 6-2 2m2-2c12-8 16 6 2 2m-3 1l-5 12m9-12l5 12" fill="none" stroke="#b2372b" stroke-width="3" />
  </svg>
{/snippet}

{#snippet candyCane()}
  <svg class="w-full overflow-visible" viewBox="0 0 24 60">
    <ellipse cx="17" cy="58" rx="9" ry="2.5" fill="#c9d8e8" />
    <path d="M17 58V14C17 1 4 1 4 14v4" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" />
    <path d="M17 58V14C17 1 4 1 4 14v4" fill="none" stroke="#c8332a" stroke-width="7" stroke-dasharray="6 7" />
  </svg>
{/snippet}

{#snippet footprints()}
  <svg class="w-full" viewBox="0 0 200 30">
    {#each [0, 1, 2, 3, 4, 5, 6, 7] as i (i)}
      <ellipse cx={10 + i * 25} cy={i % 2 ? 20 - i : 26 - i} rx="5" ry="2.5" fill="#d3e0ee" />
    {/each}
  </svg>
{/snippet}

{#snippet place(/** @type {Curve[]} */ ridge, /** @type {Item[]} */ items)}
  {#each items as item, i (i)}
    <div class="absolute -translate-x-1/2 {item.size}" style={position(ridge, item)}>
      {#if item.kind === 'farTree'}
        {@render farTree()}
      {:else if item.kind === 'pine' || item.kind === 'decorated'}
        {@render tree(item.kind === 'decorated')}
      {:else if item.kind === 'cabin'}
        {@render cabin()}
      {:else if item.kind === 'snowman'}
        <div class="origin-bottom" bind:this={snowman}>{@render snowmanArt()}</div>
      {:else if item.kind === 'gifts'}
        <div class="origin-bottom" bind:this={gifts}>{@render giftsArt()}</div>
      {:else if item.kind === 'fence'}
        {@render fence()}
      {:else if item.kind === 'lantern'}
        {@render lantern()}
      {:else if item.kind === 'candyCane'}
        {@render candyCane()}
      {:else if item.kind === 'footprints'}
        {@render footprints()}
      {/if}
    </div>
  {/each}
{/snippet}

<div class="absolute inset-0 [--hill:clamp(7rem,22svh,14rem)]">
  <!-- Wintermond -->
  <svg class="absolute top-[13svh] right-[9vw] w-[clamp(2.5rem,7vw,6rem)]" viewBox="0 0 100 100">
    <circle cx="50" cy="50" r="50" fill="#fff" opacity="0.25" />
    <circle cx="50" cy="50" r="34" fill="#fdf8e8" />
    <g fill="#eee6cd">
      <circle cx="40" cy="40" r="7" />
      <circle cx="62" cy="58" r="9" />
      <circle cx="44" cy="66" r="4" />
    </g>
  </svg>

  <!-- Berge in der Ferne -->
  <svg
    class="absolute inset-x-0 bottom-0 h-[calc(var(--hill)*2.1)] w-full"
    viewBox="0 0 1440 300"
    preserveAspectRatio="none"
  >
    <path d="M0 150L170 50l150 110 190-130 210 160 170-100 200 120 180-170 170 130v140H0z" fill="#bccde0" />
    <path
      d="M170 50l45 33-28-6-18 14-17-12-24 8zM510 30l52 40-30-8-22 18-20-16-30 12zM1270 40l52 40-31-9-21 18-21-16-29 13z"
      fill="#f4f8fc"
    />
    <path d="M0 210l120-60 160 80 180-90 190 100 220-80 200 80 210-110 160 70v100H0z" fill="#a9bfd5" />
  </svg>

  <!-- Hinterer Hügel -->
  <svg class="absolute inset-x-0 bottom-0 h-(--hill) w-full" viewBox="0 0 1440 180" preserveAspectRatio="none">
    <path d={outline(BACK)} fill="#e7eff8" stroke="#c3d4e7" stroke-width="2" vector-effect="non-scaling-stroke" />
  </svg>
  {@render place(BACK, DISTANT)}

  <!-- Vorderer Hügel -->
  <svg class="absolute inset-x-0 bottom-0 h-(--hill) w-full" viewBox="0 0 1440 180" preserveAspectRatio="none">
    <path d={outline(FRONT)} fill="#fbfdff" stroke="#c9d9ea" stroke-width="2" vector-effect="non-scaling-stroke" />
  </svg>
  {@render place(FRONT, NEAR)}
</div>

<style>
  .twinkle {
    animation: twinkle 2.8s ease-in-out infinite;
  }

  .smoke {
    opacity: 0;
    transform-box: fill-box;
    transform-origin: center;
    animation: smoke 4.8s linear infinite;
  }

  @keyframes twinkle {
    50% {
      opacity: 0.15;
    }
  }

  @keyframes smoke {
    0% {
      opacity: 0.9;
      transform: translate(0, 0) scale(0.6);
    }
    100% {
      opacity: 0;
      transform: translate(18px, -40px) scale(1.7);
    }
  }

  /* Hüttentür: Türblatt dreht sich an der linken Kante (Scharnier) zur Seite */
  .door,
  .leaf {
    transform-box: fill-box;
  }

  .leaf {
    transform-origin: left center;
    transition: transform 0.55s cubic-bezier(0.3, 0.7, 0.3, 1);
  }

  .open .leaf {
    transform: scaleX(0.14);
  }

  .spill {
    opacity: 0;
    transition: opacity 0.55s;
  }

  .open .spill {
    opacity: 0.55;
  }

  @media (prefers-reduced-motion: reduce) {
    .twinkle,
    .smoke {
      animation: none;
    }

    .leaf,
    .spill {
      transition: none;
    }
  }
</style>
