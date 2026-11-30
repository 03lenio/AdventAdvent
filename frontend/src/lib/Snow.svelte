<script>
  import { onBackground, within } from './background.js'
  import BonusSpots from './BonusSpots.svelte'
  import Landscape from './Landscape.svelte'
  import Lights from './Lights.svelte'
  import Santa from './Santa.svelte'
  import SnowmanGreeting from './SnowmanGreeting.svelte'

  /** Klickbare Dinge in der Landschaft */
  /** @type {HTMLElement | undefined} */
  let snowman = $state()
  /** @type {SVGGElement | undefined} */
  let cabinDoor = $state()
  let cabinOpen = $state(false)
  /** @type {HTMLElement | undefined} */
  let gifts = $state()
  /** @type {HTMLElement | undefined} */
  let sleigh = $state()

  /** Hand-Cursor über allem Klickbaren in der Landschaft, solange dort kein Seiteninhalt liegt */
  function onpointermove(/** @type {PointerEvent} */ e) {
    const clickable =
      (within(e, snowman) || within(e, cabinDoor, 36) || within(e, gifts) || within(e, sleigh)) && onBackground(e)
    document.documentElement.style.cursor = clickable ? 'pointer' : ''
  }

  /** Winterlandschaft hinter der Seite: Himmel, Lichter, Landschaft, Weihnachtsmann und Schneeflocken. */

  /** @typedef {{ x: number, y: number, r: number, speed: number, sway: number, phase: number, alpha: number }} Flake */

  /**
   * Svelte-Action: lässt Schneeflocken auf dem Canvas fallen.
   * @param {HTMLCanvasElement} canvas
   */
  function snowfall(canvas) {
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
    /** @type {Flake[]} */
    let flakes = []
    let width = 0
    let height = 0
    let frame = 0
    let last = 0

    /** @returns {Flake} */
    function createFlake() {
      const depth = Math.random() // 0 = weit weg, 1 = ganz nah
      return {
        x: Math.random() * width,
        y: Math.random() * height,
        r: 0.8 + depth * depth * 3,
        speed: 18 + depth * 45, // Pixel pro Sekunde
        sway: 6 + Math.random() * 18,
        phase: Math.random() * Math.PI * 2,
        alpha: 0.5 + depth * 0.45,
      }
    }

    function draw() {
      if (!ctx) return
      ctx.clearRect(0, 0, width, height)
      ctx.fillStyle = '#fff'
      for (const f of flakes) {
        ctx.globalAlpha = f.alpha
        ctx.beginPath()
        ctx.arc(f.x + Math.sin(f.phase) * f.sway, f.y, f.r, 0, Math.PI * 2)
        ctx.fill()
      }
    }

    /** @param {number} now */
    function tick(now) {
      // Begrenzen, damit die Flocken nach einem Tab-Wechsel nicht springen
      const dt = Math.min((now - last) / 1000, 0.05)
      last = now
      for (const f of flakes) {
        f.y += f.speed * dt
        f.phase += dt * 0.9
        if (f.y > height + f.r) {
          f.y = -f.r
          f.x = Math.random() * width
        }
      }
      draw()
      frame = requestAnimationFrame(tick)
    }

    function start() {
      cancelAnimationFrame(frame)
      if (reducedMotion.matches) return draw() // stehendes Bild
      last = performance.now()
      frame = requestAnimationFrame(tick)
    }

    function resize() {
      const scale = window.devicePixelRatio || 1
      const oldWidth = width
      const oldHeight = height
      width = canvas.clientWidth
      height = canvas.clientHeight
      canvas.width = width * scale
      canvas.height = height * scale
      ctx?.setTransform(scale, 0, 0, scale, 0, 0)

      // Vorhandene Flocken mitskalieren, Anzahl an die Fläche anpassen
      for (const f of flakes) {
        f.x *= width / (oldWidth || width)
        f.y *= height / (oldHeight || height)
      }
      const count = Math.min(260, Math.round((width * height) / 6000))
      flakes.length = Math.min(flakes.length, count)
      while (flakes.length < count) flakes.push(createFlake())
      draw()
    }

    const observer = new ResizeObserver(resize)
    observer.observe(canvas)
    resize()
    start()
    reducedMotion.addEventListener('change', start)

    return {
      destroy() {
        cancelAnimationFrame(frame)
        observer.disconnect()
        reducedMotion.removeEventListener('change', start)
      },
    }
  }
</script>

<div
  class="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-linear-to-b from-[#a9bfd4] via-[#c9d8e6] to-paper"
  aria-hidden="true"
>
  <Lights />
  <Landscape bind:snowman bind:cabinDoor bind:gifts {cabinOpen} />
  <Santa bind:sleigh />

  <canvas use:snowfall class="absolute inset-0 size-full"></canvas>
</div>

<!-- Außerhalb der Hintergrund-Ebene, damit Sprechblase und Bonus über der Seite liegen -->
<svelte:window {onpointermove} />
<SnowmanGreeting {snowman} />
<BonusSpots door={cabinDoor} {gifts} {sleigh} bind:doorOpen={cabinOpen} />
