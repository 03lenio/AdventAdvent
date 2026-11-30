<!-- Lichterkette am oberen Rand. -->
<script>
  // Ein Bogen ist 160 px breit, 24 Bögen reichen auch für breite Bildschirme
  const SWAGS = 24
  const BULBS = [
    { x: 20, y: 11, color: '#d9372b' },
    { x: 60, y: 19, color: '#f2b631' },
    { x: 100, y: 19, color: '#2f9e5f' },
    { x: 140, y: 11, color: '#3b82d6' },
  ]
</script>

<div class="absolute inset-x-0 top-0 flex">
  {#each { length: SWAGS }, s}
    <svg class="h-10 w-40 shrink-0 overflow-visible" viewBox="0 0 160 40">
      <path d="M0 2Q80 34 160 2" fill="none" stroke="#2f4a39" stroke-width="2" />
      {#each BULBS as { x, y, color }, b (x)}
        <rect x={x - 3} y={y - 2} width="6" height="5" rx="1" fill="#2f4a39" />
        <g class="twinkle" style:animation-delay="{-((s * 4 + b) % 7) * 0.4}s">
          <circle cx={x} cy={y + 10} r="12" fill={color} opacity="0.22" />
          <ellipse cx={x} cy={y + 9} rx="5" ry="7" fill={color} />
          <ellipse cx={x - 1.8} cy={y + 6.5} rx="1.3" ry="2.2" fill="#fff" opacity="0.7" />
        </g>
      {/each}
    </svg>
  {/each}
</div>

<style>
  .twinkle {
    animation: twinkle 2.8s ease-in-out infinite;
  }

  @keyframes twinkle {
    50% {
      opacity: 0.4;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .twinkle {
      animation: none;
    }
  }
</style>
