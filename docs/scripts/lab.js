import { init, simulate } from './model.js'

const icons = {
  box: 'M12 2 2 7.5v10L12 23l10-5.5v-10L12 2Zm0 11L2 7.5M12 13l10-5.5M12 13v10M7 5l10 5.5',
  plan: 'M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17M15 5v17',
  tool: 'M21 7a6 6 0 0 1-8 7L6 21a2.8 2.8 0 0 1-4-4l7-7A6 6 0 0 1 17 2l-4 4 4 4 4-4Z',
  pulse: 'M1 12h5l4-9 4 18 4-9h5',
  download: 'M12 2v13m-5-5 5 5 5-5M3 15v6h18v-6',
  plus: 'M4 12h16M12 4v16',
  minus: 'M4 12h16',
  reset: 'M3 4v6h6M3 10a9 9 0 1 1 1 7',
  expand: 'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
  close: 'M5 5l14 14M19 5 5 19',
  tag: 'M2 3h10l10 10-9 9L2 12ZM8 8h.1',
  help: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM9 9a3 3 0 1 1 5 2l-2 2v1m0 3v.2',
  stack: 'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
  explode: 'M12 2v6m-3-3 3-3 3 3m-3 17v-6m-3 3 3 3 3-3M1 12l6-3 5 3-5 3ZM13 12l5-3 5 3-5 3Z',
  scan: 'M2 8V3h6m8 0h6v5m0 8v5h-6M8 21H2v-5M1 12h22M8 9h8M8 15h8',
  mouse: 'M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0ZM12 6v4',
}
const $ = (id) => document.getElementById(id)
for (const el of document.querySelectorAll('[data-icon]')) {
  el.insertAdjacentHTML(
    'afterbegin',
    '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="' + icons[el.dataset.icon] + '"/></svg>',
  )
  if (el.ariaLabel) el.title = el.ariaLabel
}
const steps = [
  [
    'Check scale',
    11,
    'Print BP-11 at actual size. Measure the 50 mm line and check the cover against the paper outline. Stop if the ruler is off.',
  ],
  [
    'Prepare the shell',
    4,
    'Print the two grey plates. They hold 01 and 02 flat on the bed, with the tray open upward. Dry-fit the lift-off cover. The window belongs at the rounded end.',
  ],
  [
    'Fit grip and seats',
    5,
    'Align 06 under the tray. Its top centre sits 136 mm from the front tray edge. Bond the flat face. Seat 07 at 119 mm from that edge, 3 mm toward the USB side of centre. Seat 08 at 57 mm on the centreline.',
  ],
  [
    'Add the front lights',
    3,
    'Centre fascia 03 on the flat end, 3 mm above the base. Bond the three 04 rings at 13, 39 and 65 mm from one side. Centre a translucent 05 disc on each. These three lenses are decorative.',
  ],
  [
    'Finish surfaces',
    10,
    'Remove the cover. Mask the bonding surfaces, openings and lens faces. Smooth and prime the shell. Apply thin satin coats using the colour key. Allow the finish to cure before fitting electronics.',
  ],
  [
    'Build the chamber',
    6,
    'Centre 09 on the round opening in 02. Seat the wide foot of 11 over the opening, then slide 10 over it. Dry-fit the 0.5 mm radial gap and bond only at the rim. Use translucent green for the dome and frosted material for the core. Keep it dry.',
  ],
  [
    'Load the display',
    7,
    'Compile Portal.ino for M5StickS3 with M5Unified and Adafruit NeoPixel. Transfer over USB-C with the unit outside the tray. Check C-137 and tap A twice to change the destination.',
  ],
  [
    'Connect the lights',
    9,
    'Power off. Connect the StickS3 Grove port to the RGB input using the keyed four-wire cable. Yellow carries G9 data. Leave the output port empty. Use the internal battery or USB only. Test before mounting.',
  ],
  [
    'Route and close',
    8,
    'Use 1 mm removable pads on 07 and 08. Set the screen upward, USB toward the nearest long edge and RGB facing the chamber. Loop the lead along the tray perimeter away from seats and speaker. Check plug clearance. Secure 02 with removable tape over both long seams.',
  ],
  [
    'Test the prop',
    1,
    'Tap the exposed A key for a pulse. Double tap to travel, hold to cycle volume and triple tap for brightness. Check that the lights dim to off after one idle minute and that the next press only wakes the prop. Lift the cover for USB access. No actual interdimensional travel expected.',
  ],
]
const titles = await (await fetch('scripts/sheets.json')).json()
const files = await (await fetch('scripts/files.json')).json()
const filament = await (await fetch('scripts/filament.json')).json()
const groups = {
  '03': 'Front lights',
  '04': 'Outer casing',
  '05': 'Grip and supports',
  '06': 'Fluid chamber',
  '07': 'Dimension display',
  '09': 'RGB unit',
}
const key = 'c137-build-v1'
let progress = 0,
  inch = false,
  rev = 0,
  ctx,
  raf,
  destination = 'C-137',
  level = 0.85,
  volume = 0.25
try {
  progress = Number(localStorage.getItem(key)) || 0
} catch {}
const content = $('content'),
  panel = $('panel')
const bp = (n) => 'BP-' + String(n).padStart(2, '0')
const link = (file, label = file) =>
  '<a download href="downloads/' + file + '">' + label + ' <span>↓</span></a>'
const row = (url, label) => '<a class="row" href="#' + url + '">' + label + '</a>'
const sheetLink = (n) => row('blueprints-' + n, 'Open ' + bp(n))
const picture = (n) =>
  '<img alt="' + bp(n) + ' • ' + titles[n - 1] + '" src="downloads/' + bp(n) + '.svg">'
const options = (list, n) =>
  list
    .map(
      (t, i) =>
        '<option value="' + (i + 1) + '" ' + (n === i + 1 ? 'selected' : '') + '>' + t + '</option>',
    )
    .join('')
function measure(n) {
  return inch ? +(n / 25.4).toFixed(3) + ' in' : n + ' mm'
}
function convert() {
  document.body.classList.toggle('inch', inch)
  $('size').textContent = measure(205)
  document.querySelectorAll('[data-mm]').forEach((t) => (t.textContent = measure(+t.dataset.mm)))
  document.querySelectorAll('[data-original]').forEach((t) => {
    t.textContent = inch
      ? t.dataset.original.replace(
          /(\d+(?:\.\d+)?(?: x \d+(?:\.\d+)?)*) mm/g,
          (_, values) =>
            values
              .split(' x ')
              .map((n) => +(n / 25.4).toFixed(3))
              .join(' x ') + ' in',
        )
      : t.dataset.original
  })
  if ($('convert')) $('convert').textContent = inch ? 'Inches' : 'Millimetres'
}
$('units').onclick = () => {
  inch = !inch
  convert()
}
function open(title, html) {
  $('panelTitle').textContent = title
  content.innerHTML = html
  panel.scrollTop = 0
  $('panelTitle').focus({ preventScroll: true })
}
function assembly(n) {
  const [title, s, description] = steps[n - 1]
  const done = steps.filter((_, i) => progress & (1 << i)).length
  open(
    'Assembly',
    '<small>' +
      done +
      ' of ' +
      steps.length +
      ' complete</small><progress aria-label="Build completion" max="' +
      steps.length +
      '" value="' +
      done +
      '"></progress><select aria-label="Build step" id="step">' +
      options(
        steps.map(([t], i) => i + 1 + '. ' + t),
        n,
      ) +
      '</select><h3>' +
      title +
      '</h3>' +
      picture(s) +
      '<p>' +
      description +
      '</p><label><input id="done" type="checkbox" ' +
      (progress & (1 << (n - 1)) ? 'checked' : '') +
      '> Step complete</label><div id="storage"></div>' +
      (n > 1 ? '<a class="action" href="#assembly-' + (n - 1) + '">Back</a> ' : '') +
      (n < steps.length ? '<a class="primary" href="#assembly-' + (n + 1) + '">Next step →</a>' : '') +
      sheetLink(s) +
      (n === 1 ? row('shopping', 'Shopping list') : '') +
      row('help', 'Troubleshooting'),
  )
  $('step').onchange = (e) => (location.hash = 'assembly-' + e.target.value)
  $('done').onchange = () => {
    progress ^= 1 << (n - 1)
    assembly(n)
    $('done').focus()
    try {
      localStorage.setItem(key, progress)
    } catch {
      $('storage').textContent = 'Storage unavailable. Progress lasts until reload.'
    }
  }
}
function simulator() {
  const destinations = ['C-137', 'C-500', 'E-616', 'F-042']
  open(
    'Simulator',
    '<div id="readout">' +
      destination +
      '</div><label>Destination<select id="dest">' +
      destinations
        .map((d) => '<option ' + (d === destination ? 'selected' : '') + '>' + d + '</option>')
        .join('') +
      '</select></label><label>Brightness<input id="light" type="range" min="10" value="' +
      level * 100 +
      '"></label><label>Volume<input id="volume" type="range" value="' +
      volume * 100 +
      '"></label><button class="primary" id="go">Activate portal</button><p id="state" role="status">Idle · Garage intact.</p>' +
      sheetLink(7) +
      link('Portal.ino', 'Firmware'),
  )
  $('dest').onchange = (e) => {
    destination = e.target.value
    $('readout').textContent = destination
    simulate(destination, level)
  }
  $('light').oninput = (e) => {
    level = e.target.value / 100
    simulate(destination, level)
  }
  $('volume').oninput = (e) => (volume = e.target.value / 100)
  const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches
  let lastFrame = 0
  function breathe(now) {
    if (quiet) return
    if (now - lastFrame > 65) {
      simulate(destination, level, 0.95 + 0.2 * Math.sin(now * 0.0025))
      lastFrame = now
    }
    raf = requestAnimationFrame(breathe)
  }
  breathe(performance.now())
  $('go').onclick = async () => {
    cancelAnimationFrame(raf)
    $('go').disabled = true
    $('state').textContent = 'Active · Stand clear of the laundry.'
    const start = performance.now()
    function pulse(now) {
      const t = (now - start) / 1000
      if (t < 1.1) {
        simulate(destination, level, quiet ? 1.5 : 2.4 + 0.9 * Math.sin(18 * t))
        raf = requestAnimationFrame(pulse)
      } else {
        simulate(destination, level)
        breathe(now)
        $('go').disabled = false
        $('state').textContent = 'Idle · Back in ' + destination + '.'
      }
    }
    pulse(start)
    if (!volume) return
    try {
      ctx ??= new AudioContext()
      await ctx.resume()
      const buf = ctx.createBuffer(1, 12000, 16000),
        samples = buf.getChannelData(0)
      let phase = 0
      for (let i = 0; i < 12000; i++) {
        const t = i / 16000
        phase += (2 * Math.PI * (160 + 930 * Math.exp(-5 * t) + 72 * Math.sin(46 * t))) / 16000
        samples[i] =
          0.38 *
          volume *
          Math.sin((Math.PI * t) / 0.75) *
          (Math.sin(phase) + 0.35 * Math.sin(2.03 * phase))
      }
      const node = ctx.createBufferSource()
      node.buffer = buf
      node.connect(ctx.destination)
      node.start()
    } catch {
      if ($('state')) $('state').textContent = 'Audio unavailable in this browser.'
    }
  }
}
async function blueprints(n, token) {
  open(
    'Blueprints',
    '<div class="tools"><select id="sheet" aria-label="Drawing">' +
      options(
        titles.map((t, i) => bp(i + 1) + ' · ' + t),
        n,
      ) +
      '</select><button id="convert"></button><button id="marks" aria-pressed="true">Annotations</button><button id="smaller" aria-label="Zoom out drawing">−</button><button id="larger" aria-label="Zoom in drawing">+</button></div><div class="sheet" tabindex="0" aria-label="Technical drawing"></div><div class="tools">' +
      link(bp(n) + '.pdf', 'PDF') +
      link(bp(n) + '.svg', 'SVG') +
      '<a href="#print">Print assistant</a><a href="#assembly-' +
      (steps.findIndex((s) => s[1] === n) + 1 || 1) +
      '">Assembly</a></div><small>Converted dimensions are rounded. Print the metric PDF at 100%.</small>',
  )
  $('sheet').onchange = (e) => (location.hash = 'blueprints-' + e.target.value)
  const area = document.querySelector('.sheet')
  const svg = await (await fetch('downloads/' + bp(n) + '.svg')).text()
  if (token !== rev) return
  area.innerHTML = svg
  area.querySelectorAll('text').forEach((t) => {
    if (!t.dataset.mm && /\d mm/.test(t.textContent)) t.dataset.original = t.textContent
  })
  let zoom = 100
  function scale(d) {
    zoom = Math.max(100, Math.min(500, zoom + d))
    area.firstChild.style.width = zoom + '%'
  }
  $('larger').onclick = () => scale(50)
  $('smaller').onclick = () => scale(-50)
  $('marks').onclick = (e) => e.target.setAttribute('aria-pressed', !area.classList.toggle('clean'))
  $('convert').onclick = $('units').onclick
  convert()
}
function printGuide() {
  open(
    'Print assistant',
    picture(11) +
      '<label>Paper size<select id="paper"><option>A4</option><option>Letter</option></select></label><p>Use landscape orientation. Set actual size or 100% and switch off fit to page. Check the ruler before tracing the cover and front face.</p><div id="template"></div><label>Measured ruler in mm<input type="number" step=".1" min="0" id="check"></label><p id="result" role="status"></p>' +
      sheetLink(11),
  )
  const choose = () =>
    ($('template').innerHTML = link(
      $('paper').value + '.pdf',
      'Full-size ' + $('paper').value + ' template',
    ))
  $('paper').onchange = choose
  choose()
  $('check').oninput = (e) => {
    const v = e.target.valueAsNumber
    $('result').textContent =
      v > 0
        ? v === 50
          ? 'Scale checks out.'
          : 'Check print settings. Try ' + (5000 / v).toFixed(2) + '% from a 100% print and remeasure.'
        : 'Enter a positive length.'
  }
}
const fileLinks = (test) => files.filter(test).map((f) => link(f)).join('')
function shopping() {
  const doc = (url, label) => '<a href="https://docs.m5stack.com/en/' + url + '">' + label + ' ↗</a>'
  const grams = (colour) => ' At most ' + filament[colour] + ' g.'
  const items = [
    ['1 × M5StickS3, K150', 'Controller with the screen, speaker, buttons and battery. ' + doc('core/StickS3', 'Specifications')],
    ['1 × Unit RGB, U003', 'Three LEDs that light the chamber. ' + doc('unit/Unit_RGB', 'Specifications')],
    ['1 × Grove cable, HY2.0-4P', 'Straight, four wires, about 200 mm. Check whether one comes with the RGB unit.'],
    ['1 × USB-C data cable', 'Loads the firmware and charges the battery. A charge-only cable will not work.'],
    ['Grey PLA', 'Shell, cover, grip, seats and collar.' + grams('grey')],
    ['Charcoal PLA', 'Front panel and three rings.' + grams('charcoal')],
    ['Translucent green PETG', 'Dome and three lenses.' + grams('green')],
    ['Frosted translucent PETG', 'Chamber core.' + grams('frosted')],
    ['2 × foam pad, 1 mm, removable', 'Hold the controller and the RGB unit on their seats.'],
    ['Plastic adhesive', 'For the permanent joints. It must suit both PLA and PETG.'],
    ['Low-tack tape', 'Holds the cover and masks the paint.'],
    ['Primer and satin paint', 'Colours are on BP-10. Not needed if you print in colour.'],
    ['Metric ruler', 'Checks the 50 mm line on BP-11.'],
  ]
  open(
    'Shopping list',
    '<ul class="shopping">' +
      items.map(([name, note]) => '<li><b>' + name + '</b><br>' + note + '</li>').join('') +
      '</ul><p>Weights are for solid parts without supports. Normal infill uses less.</p>' +
      sheetLink(10) +
      row('downloads', 'Print files') +
      row('assembly-1', 'Start building'),
  )
}
function downloads() {
  open(
    'Downloads',
    '<a class="primary" download href="downloads/C137.zip">Download build kit ↓</a><p>All drawings, printable parts, editable model, firmware and build notes.</p>' +
      row('shopping', 'Shopping list') +
      row('print', 'Print assistant') +
      link('C137.pdf', 'All 11 drawings · PDF') +
      link('C137.blend', 'Blender master') +
      link('C137.glb', 'Assembled GLB') +
      link('Portal.ino', 'Firmware') +
      '<details><summary>Print plates · 3MF</summary><p>Each plate uses one filament and is laid out for a 220 × 220 mm bed.</p>' +
      fileLinks((f) => f.endsWith('.3mf')) +
      '</details><details><summary>Individual drawings</summary>' +
      titles
        .map(
          (t, i) =>
            '<p>' +
            bp(i + 1) +
            ' ' +
            t +
            '</p><div class="tools">' +
            link(bp(i + 1) + '.pdf', 'PDF') +
            link(bp(i + 1) + '.svg', 'SVG') +
            '</div>',
        )
        .join('') +
      '</details><details><summary>Single parts, flat on the bed · STL</summary>' +
      fileLinks((f) => f.endsWith('-print.stl')) +
      '</details><details><summary>Single parts, in assembled position · STL</summary>' +
      fileLinks((f) => f.endsWith('.stl') && !f.endsWith('-print.stl')) +
      '</details>' +
      row('help', 'Troubleshooting and credits') +
      '<a href="https://github.com/Gitguy268/C137-Portal-Gun">GitHub repository ↗</a>',
  )
}
function help() {
  const qa = [
    [
      'How do I inspect parts?',
      'Drag or use the arrow keys on the model. Pinch, scroll or use + and − to zoom. Parts opens a keyboard-friendly list. Escape closes the panel.',
    ],
    [
      'Cover won’t sit flat',
      'Remove the electronics. Check the 50 mm ruler, 3 mm cover and window. Reseat the cable outside the seam. Never compress the battery.',
    ],
    [
      'Blank or upside-down display',
      'Tap A and wait for the click sequence. Check USB power outside the tray. If inverted, change setRotation(1) to setRotation(3) and compile again.',
    ],
    [
      'No green light',
      'Power off. Check the RGB input end, yellow G9 and the keyed connector. Tap A to wake. Never inject power into the Grove port.',
    ],
    ['No sound', 'Hold A to cycle out of mute. Check the speaker opening with the cover lifted.'],
    [
      'Firmware won’t load',
      'Select M5StickS3 and its USB serial port. Use a data cable. Check the build versions in the repository.',
    ],
    [
      'Progress disappeared',
      'Progress is stored in this browser. Private windows and clearing site data can remove it.',
    ],
  ]
  open(
    'Field notes',
    qa.map(([q, a]) => '<details><summary>' + q + '</summary><p>' + a + '</p></details>').join('') +
      row('print', 'Print assistant') +
      '<h3>Unofficial fan project</h3><p>Non-firing display prop. Dimensions are reconstructed. Physical fit and performance await a prototype. Rick and Morty belongs to its respective rights holders.</p><a href="https://github.com/Gitguy268/C137-Portal-Gun/tree/main/references">Sources and credits ↗</a>',
  )
}
function route() {
  const token = ++rev
  const [page, id] = location.hash.slice(1).split('-')
  const valid = [
    'parts',
    'blueprints',
    'assembly',
    'simulator',
    'help',
    'print',
    'downloads',
    'shopping',
    'part',
  ].includes(page)
  cancelAnimationFrame(raf)
  simulate(destination, level)
  $('stage').inert = page === 'blueprints'
  document.querySelector('.dock').inert = page === 'blueprints'
  document.querySelector('.camera').inert = page === 'blueprints'
  $('lab').classList.toggle('open', valid)
  $('lab').classList.toggle('wide', page === 'blueprints')
  panel.hidden = !valid
  document.body.classList.remove('expanded')
  $('expand').setAttribute('aria-label', 'Expand workbench')
  for (const a of document.querySelectorAll('header a')) {
    const active = a.hash === '#' + (valid ? page : 'workbench')
    a.classList.toggle('active', active)
    if (active) a.setAttribute('aria-current', 'page')
    else a.removeAttribute('aria-current')
  }
  if (!valid) return
  const n = Number(id)
  if (page === 'blueprints') return blueprints(Number.isInteger(n) && n >= 1 && n <= 11 ? n : 1, token)
  if (page === 'assembly') return assembly(Number.isInteger(n) && n >= 1 && n <= steps.length ? n : 1)
  if (page === 'simulator') return simulator()
  if (page === 'print') return printGuide()
  if (page === 'downloads') return downloads()
  if (page === 'help') return help()
  if (page === 'shopping') return shopping()
  if (page === 'part' && Object.hasOwn(groups, id)) {
    const index = steps.findIndex((s) => s[1] === n)
    return open(
      groups[id],
      picture(n) +
        '<p>' +
        steps[index][2] +
        '</p>' +
        sheetLink(n) +
        row('assembly-' + (index + 1), 'Assembly step ' + (index + 1)) +
        row('parts', 'All parts'),
    )
  }
  open(
    'Parts',
    Object.entries(groups)
      .map(([id, t]) => row('part-' + id, t))
      .join('') +
      row('assembly-9', 'Cable routing') +
      row('blueprints-2', 'All five views'),
  )
}
document
  .querySelectorAll('[data-page]')
  .forEach((b) => (b.onclick = () => (location.hash = b.dataset.page)))
$('close').onclick = () => {
  location.hash = 'workbench'
  document.querySelector('canvas').focus()
}
window.onkeydown = (e) => {
  if (e.key === 'Escape') $('close').click()
}
window.onhashchange = route
route()
init()
