<!-- Weihnachtsmann im Schlitten: fliegt ab und zu von links nach rechts über den Himmel. -->
<script>
  /** @type {{ sleigh?: HTMLElement }} sleigh = Element des Schlittens, für den Bonus-Klick */
  let { sleigh = $bindable() } = $props()
</script>

<div bind:this={sleigh} class="flight absolute top-[9svh] left-0 w-[clamp(13rem,30vw,22rem)]">
  <svg class="bob w-full overflow-visible" viewBox="0 0 330 110">
    <!-- Zügel -->
    <path d="M86 62Q150 82 186 52Q235 76 281 52" fill="none" stroke="#6b4a32" stroke-width="1.5" />

    <!-- Geschenkesack -->
    <path d="M18 66C4 48 14 28 30 31l-4-9 14 3-3 8c16 4 20 22 10 33z" fill="#7b876f" />
    <path d="M28 32l11 2" stroke="#f6f0e6" stroke-width="2.5" stroke-linecap="round" />

    <!-- Weihnachtsmann -->
    <path d="M46 70c-2-22 6-32 18-32s19 11 18 32z" fill="#b2372b" />
    <path d="M70 50l18 11" stroke="#b2372b" stroke-width="8" stroke-linecap="round" />
    <circle cx="89" cy="62" r="4" fill="#1f2b23" />
    <circle cx="65" cy="30" r="9" fill="#f1c7a8" />
    <path d="M56 32q1 18 12 18t10-17q-6 5-11 1-5 4-11-2z" fill="#fff" />
    <circle cx="69" cy="28" r="1.4" fill="#26302a" />
    <path d="M55 25C56 10 66 6 75 23L52 13z" fill="#b2372b" />
    <rect x="54" y="20" width="23" height="6" rx="3" fill="#fff" />
    <circle cx="51" cy="13" r="4" fill="#fff" />

    <!-- Schlitten -->
    <path d="M14 52c4 10 12 14 28 14h46c6 0 9-5 10-11 9 4 9 17 2 24-5 5-12 7-20 7H42c-18 0-29-12-28-34z" fill="#922b21" />
    <path d="M20 66q8 11 26 11h40q10 0 15-6" fill="none" stroke="#d9a441" stroke-width="2.5" />
    <path d="M40 86v10M80 86v10M16 96h86c14 0 17-14 7-17" fill="none" stroke="#d9a441" stroke-width="4" stroke-linecap="round" />

    <!-- Zwei Rentiere -->
    {#each [150, 245] as x (x)}
      <g transform="translate({x} 0)">
        <path
          d="M14 64L0 82l-6 9M22 66l-6 18 2 10M46 66l14 12 13 1M52 62l17 7 8 10"
          fill="none"
          stroke="#6b4a32"
          stroke-width="4"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <ellipse cx="32" cy="60" rx="25" ry="12" fill="#8a6043" />
        <path d="M8 55L0 48l11 2z" fill="#f6f0e6" />
        <path d="M45 58l9-24 10 5-7 25z" fill="#8a6043" />
        <ellipse cx="65" cy="35" rx="13" ry="8" transform="rotate(18 65 35)" fill="#8a6043" />
        <path d="M54 31l-9-5 11-1z" fill="#6b4a32" />
        <path
          d="M59 28q-8-10-3-21m0 11l-9-7m9 0l6-6M65 29q2-10 13-17m-8 8l-2-11m7 7l10 1"
          fill="none"
          stroke="#6b4a32"
          stroke-width="2.5"
          stroke-linecap="round"
        />
        <circle cx="67" cy="33" r="1.6" fill="#26302a" />
        <circle cx="77" cy="40" r="2.8" fill="#26302a" />
        <path d="M47 50l13 6" stroke="#b2372b" stroke-width="3.5" stroke-linecap="round" />
        <circle cx="54" cy="57" r="3" fill="#d9a441" />
      </g>
    {/each}
  </svg>
</div>

<style>
  /* Ein Durchlauf dauert 40 s: 12 s Flug, danach Pause außerhalb des Bildes */
  .flight {
    animation: fly 40s linear 3s infinite backwards;
  }

  .bob {
    animation: bob 2.2s ease-in-out infinite alternate;
  }

  @keyframes fly {
    0% {
      transform: translate(-100%, 5svh);
    }
    15% {
      transform: translate(calc(50vw - 50%), -3svh);
    }
    30%,
    100% {
      transform: translate(100vw, 2svh);
    }
  }

  @keyframes bob {
    from {
      transform: translateY(-4px) rotate(-1.5deg);
    }
    to {
      transform: translateY(4px) rotate(1.5deg);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .flight {
      display: none;
    }
  }
</style>
