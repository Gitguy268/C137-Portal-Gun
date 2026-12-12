import * as T from './three.min.js'
const $ = (id) => document.getElementById(id)
const canvas = document.querySelector('canvas'),
  stage = $('stage')
const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 4)
const scene = new T.Scene(),
  controls = new T.OrbitControls(camera, canvas)
const ray = new T.Raycaster(),
  parts = []
const targets = {
  '01': '04',
  '02': '04',
  '03': '03',
  '04': '03',
  '05': '03',
  '06': '05',
  '07': '05',
  '08': '05',
  '09': '06',
  10: '06',
  11: '06',
  E1: '07',
  E2: '09',
}
const notes = [
  ['10', 'Fluid chamber', [-26, 83, 0], -1, -1],
  ['05', 'Emitter array', [-90, 18, 0], -1, 1],
  ['E1', 'Dimension display', [46, 33, -12], 1, -1],
  ['06', 'Handle', [91, -54, 0], 1, 1],
]
const offset = {
  '01': [0, -12, 0],
  '02': [0, 45, 0],
  '03': [-22, 0, 0],
  '04': [-44, 0, 0],
  '05': [-65, 0, 0],
  '06': [24, -40, 0],
  '07': [0, 3, 0],
  '08': [0, 3, 0],
  '09': [0, 64, 0],
  10: [0, 134, 0],
  11: [0, 82, 0],
  E1: [0, 26, 0],
  E2: [0, 26, 0],
}
let renderer,
  amount = 0,
  xray = false,
  light = 1,
  power = 1,
  code = 'C-137'
const pick = (id) => (location.hash = 'part-' + targets[id])
function reset() {
  camera.position.set(-0.42, 0.39, 0.69)
  controls.target.set(0.006, 0.009 + 0.05 * amount, 0)
  camera.zoom = 1
  camera.updateProjectionMatrix()
  controls.update()
}
controls.enablePan = false
controls.minZoom = 0.42
controls.maxZoom = 3
function zoom(f) {
  camera.zoom = Math.min(3, Math.max(0.42, camera.zoom * f))
  camera.updateProjectionMatrix()
  draw()
}
$('plus').onclick = () => zoom(1.2)
$('minus').onclick = () => zoom(1 / 1.2)
$('reset').onclick = reset
$('expand').onclick = () => {
  const big = document.body.classList.toggle('expanded')
  $('expand').setAttribute('aria-label', big ? 'Restore workbench' : 'Expand workbench')
}
canvas.onkeydown = (e) => {
  if (e.key === '+' || e.key === '=') zoom(1.2)
  if (e.key === '-') zoom(1 / 1.2)
  if (!e.key.startsWith('Arrow')) return
  e.preventDefault()
  const v = camera.position.clone().sub(controls.target)
  const axis =
    e.key === 'ArrowRight' || e.key === 'ArrowLeft'
      ? camera.up
      : new T.Vector3().crossVectors(camera.up, v).normalize()
  v.applyAxisAngle(axis, ['ArrowRight', 'ArrowUp'].includes(e.key) ? 0.14 : -0.14)
  camera.position.copy(v.add(controls.target))
  controls.update()
}
let down
canvas.addEventListener('pointerdown', (e) => (down = [e.clientX, e.clientY]))
function hit(e) {
  const r = canvas.getBoundingClientRect()
  ray.setFromCamera(
    { x: (2 * (e.clientX - r.left)) / r.width - 1, y: 1 - (2 * (e.clientY - r.top)) / r.height },
    camera,
  )
  return ray
    .intersectObjects(parts, false)
    .find((h) => h.object.visible && h.object.material.opacity > 0.2)?.object
}
canvas.addEventListener('pointerup', (e) => {
  if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) {
    const part = hit(e)
    if (part) pick(part.userData.id)
  }
})
canvas.addEventListener('pointermove', (e) => {
  if (!e.buttons) canvas.style.cursor = hit(e) ? 'pointer' : 'grab'
})
function resize() {
  const w = stage.clientWidth,
    h = stage.clientHeight
  if (!w || !h || !renderer) return
  const height = Math.max(0.204, (0.267 * h) / w) * (1 + 0.79 * amount)
  camera.top = height / 2
  camera.bottom = -height / 2
  camera.right = (height * w) / h / 2
  camera.left = -camera.right
  camera.updateProjectionMatrix()
  renderer.setSize(w, h, false)
  draw()
}
function draw() {
  if (!renderer) return
  renderer.render(scene, camera)
  const w = stage.clientWidth,
    h = stage.clientHeight
  let lines = ''
  for (const [id, title, point, dx, dy, button] of notes) {
    const v = new T.Vector3(...point)
      .addScaledVector(new T.Vector3(...offset[id]), amount)
      .multiplyScalar(0.001)
      .project(camera)
    const x = ((v.x + 1) * w) / 2,
      y = ((1 - v.y) * h) / 2
    const half = button.offsetWidth / 2 + 6
    let tx = Math.min(w - half - (w > 650 ? 65 : 0), Math.max(half, x + dx * Math.min(w * 0.16, 224)))
    let ty = Math.min(h - 22, Math.max(24, y + dy * Math.min(h * 0.15, 105)))
    if (id === '10' && w > 650) tx = Math.max(half, tx - 55)
    const titleBox = document.querySelector('.heading').getBoundingClientRect()
    if (w > 650 && tx - half < titleBox.right)
      ty = Math.max(ty, titleBox.bottom - stage.getBoundingClientRect().top + 29)
    button.style.left = tx + 'px'
    button.style.top = ty + 'px'
    button.hidden = x < 0 || y < 0 || x > w || y > h
    if (!button.hidden)
      lines +=
        '<path d="M' +
        tx +
        ' ' +
        (ty + (ty < y ? 16 : -19)) +
        ' Q' +
        (id === '10' ? x - 68 : tx - dx * 25) +
        ' ' +
        (id === '10' ? ty : y + dy * 24) +
        ' ' +
        x +
        ' ' +
        y +
        '"/><circle cx="' +
        x +
        '" cy="' +
        y +
        '" r="5" fill="#10303b"/><circle cx="' +
        x +
        '" cy="' +
        y +
        '" r="1"/>'
  }
  $('leaders').innerHTML = lines
}
function layout() {
  for (const o of parts) {
    const { id, base, opacity } = o.userData
    if (id === '11') o.children.forEach((b) => (b.visible = amount < 0.2))
    o.position.copy(base).addScaledVector(new T.Vector3(...offset[id]), amount * 0.001)
    const ghost = xray && ['01', '02', '06', '10', '03'].includes(id)
    o.material.opacity = ghost ? 0.12 : opacity
    o.material.transparent = ghost || opacity < 1
    o.material.depthWrite = !o.material.transparent
    o.children.forEach((c) => {
      if (c.isLineSegments) c.material.opacity = ghost ? 0.23 : 1
    })
  }
  resize()
}
$('explode').oninput = (e) => {
  const shift = (e.target.value / 100 - amount) * 0.05
  controls.target.y += shift
  camera.position.y += shift
  controls.update()
  amount = e.target.value / 100
  document.querySelector('output').value = e.target.value + '%'
  layout()
}
$('tags').onclick = (e) => {
  const on = e.currentTarget.getAttribute('aria-pressed') !== 'true'
  e.currentTarget.setAttribute('aria-pressed', on)
  $('labels').style.display = $('leaders').style.display = on ? '' : 'none'
  draw()
}
$('xray').onclick = (e) => {
  xray = !xray
  e.currentTarget.setAttribute('aria-pressed', xray)
  layout()
}
const masks = [63, 6, 91, 79, 102, 109, 125, 7, 127, 111]
const lcd = document.createElement('canvas')
lcd.width = 520
lcd.height = 280
const texture = new T.CanvasTexture(lcd)
texture.colorSpace = T.SRGBColorSpace
function display() {
  const ctx = lcd.getContext('2d')
  ctx.fillStyle = '#160b15'
  ctx.fillRect(0, 0, 520, 280)
  for (let i = 0; i < 5; i++) {
    const mask = { C: 57, E: 121, F: 113, '-': 64 }[code[i]] ?? masks[+code[i]]
    const bars = [
      [10, 0, 64, 12],
      [72, 10, 12, 78],
      [72, 100, 12, 78],
      [10, 176, 64, 12],
      [0, 100, 12, 78],
      [0, 10, 12, 78],
      [10, 88, 64, 12],
    ]
    bars.forEach(([x, y, w, h], j) => {
      ctx.fillStyle = mask & (1 << j) ? '#ff332e' : '#301122'
      ctx.fillRect(17 + i * 100 + x, 46 + y, w, h)
    })
  }
  texture.needsUpdate = true
}
export function simulate(dest, brightness, boost = 1) {
  if (dest !== code) {
    code = dest
    display()
  }
  light = brightness
  power = boost
  for (const o of parts) {
    if (o.name === '11-Core') o.material.emissiveIntensity = light * power
    if (o.name === '10-Dome') o.material.emissiveIntensity = 0.33 * light * power
    if (o.name === 'E1-LCD') o.material.color.setScalar(light)
  }
  for (const s of halos) s.material.opacity = Math.min(0.83, light * power * 0.47)
  if (!$('lab').classList.contains('wide')) draw()
}
const halos = []
function glow(o, size, y) {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  g.addColorStop(0, '#aaff47')
  g.addColorStop(0.46, '#71ff2880')
  g.addColorStop(1, '#67ff2000')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  const sprite = new T.Sprite(
    new T.SpriteMaterial({
      map: new T.CanvasTexture(c),
      blending: T.AdditiveBlending,
      transparent: true,
      opacity: 0.46,
      depthWrite: false,
    }),
  )
  sprite.scale.setScalar(size)
  sprite.position.set(0, y, 0)
  o.add(sprite)
  halos.push(sprite)
}
export async function init() {
  try {
    renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true })
    renderer.setPixelRatio(Math.min(2, devicePixelRatio))
    scene.add(new T.HemisphereLight(0xeeffff, 0x8293ab, 1.4))
    const sun = new T.DirectionalLight(0xfff9e4, 1.7)
    sun.position.set(-3, 6, 2)
    scene.add(sun)
    const rim = new T.DirectionalLight(0x74edff, 1.4)
    rim.position.set(1, 2, -4)
    scene.add(rim)
    const model = (await new T.GLTFLoader().loadAsync('downloads/C137.glb')).scene
    model.traverse((o) => {
      if (o.isMesh) parts.push(o)
    })
    for (const o of parts) {
      o.material = o.material.clone()
      const id = o.name.slice(0, 2)
      o.userData = { id, base: o.position.clone(), opacity: o.material.opacity }
      if (o.name.startsWith('E1-Digit')) o.visible = false
      if (o.name === 'E1-LCD') {
        o.material = new T.MeshBasicMaterial({ map: texture })
        const attr = o.geometry.attributes
        for (let i = 0; i < attr.position.count; i++)
          attr.uv.setXY(i, 0.5 + attr.position.getZ(i) / 26, 0.5 + attr.position.getX(i) / 14)
      }
      if (id === '10') {
        o.material.onBeforeCompile = (shader) => {
          shader.fragmentShader = shader.fragmentShader.replace(
            '#include <opaque_fragment>',
            `
            float edge = 1.0 - abs(normal.z);
            vec2 p = normal.xy;
            float shine = smoothstep(.96,.98,dot(normal,normalize(vec3(-.5,.55,.73))));
            float glow = smoothstep(.38,.84,edge);
            outgoingLight=mix(vec3(.016,.68,.018),vec3(.42,1.,.04),glow)*totalEmissiveRadiance.g*3.;
            outgoingLight+=shine*vec3(.95,1.,.76);
            diffuseColor.a*=1.+glow*1.6+shine*2.;
            #include <opaque_fragment>`,
          )
        }
        o.material.opacity = 0.26
        o.userData.opacity = 0.26
        o.material.roughness = 0.15
        glow(o, 122, 74)
        halos.at(-1).position.x = -26
      }
      if (id === '05') glow(o, 42, 0)
      if (id === '11') {
        o.material.color.setHex(0x54de19)
        o.material.emissive.setHex(0x87ff16)
        for (let i = 0; i < 32; i++) {
          const bubble = new T.Mesh(
            new T.SphereGeometry(0.65 + (i % 4) * 0.42, 10, 8),
            new T.MeshBasicMaterial({ color: i % 3 ? 0xe7ff77 : 0x42c942 }),
          )
          bubble.position.set(-26 + 18 * Math.cos(4 * i), 44 + 1.48 * i, 18 * Math.sin(4 * i))
          o.add(bubble)
        }
      }
      if (!id.startsWith('E') && id !== '11') {
        const edges = new T.LineSegments(
          new T.EdgesGeometry(o.geometry, 22),
          new T.LineBasicMaterial({ color: 0x101925, transparent: true }),
        )
        o.add(edges)
      }
    }
    scene.add(model)
    for (const note of notes) {
      const b = document.createElement('button')
      b.textContent = note[1]
      b.onclick = () => pick(note[0])
      note.push(b)
      $('labels').append(b)
    }
    display()
    $('status').hidden = true
    reset()
    controls.addEventListener('change', draw)
    new ResizeObserver(resize).observe(stage)
    document.fonts.ready.then(draw)
    layout()
    simulate(code, light, power)
  } catch (error) {
    console.error(error)
    $('status').innerHTML = '3D unavailable. <a href="#blueprints">Open drawings</a> or enable WebGL 2.'
  }
}
