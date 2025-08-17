// Single-file D2 router: hash-based navigation, no extra pages needed
import { D2 } from 'https://esm.sh/@terrastruct/d2@0.1.31'

const ROUTES = {
  // Main architecture (default)
  main: './diagrams/main.d2',
  test: './diagrams/test.d2',
  
  // Main architecture
  'main-arch': './diagrams/main.d2',
  
  // Core data platform layers
  sources: './diagrams/sources.d2',
  ingestion: './diagrams/ingestion.d2',
  storage: './diagrams/storage.d2',
  processing: './diagrams/processing.d2',
  analytics: './diagrams/analytics.d2',
  visualization: './diagrams/visualization.d2',
  serving: './diagrams/serving.d2',
  
  // Cross-cutting concerns
  governance: './diagrams/governance.d2',
  orchestration: './diagrams/orchestration.d2',
  quality: './diagrams/quality.d2',
  
  // Enabling layers
  infrastructure: './diagrams/infrastructure.d2',
  integration: './diagrams/integration.d2',
  security: './diagrams/security.d2',
  
  // Legacy routes for backward compatibility
  acquisition: './diagrams/sources.d2',
  enrichment: './diagrams/processing.d2',
  utilities: './diagrams/infrastructure.d2'
}

function currentRoute() {
  const h = (location.hash || '#main').slice(1).toLowerCase()
  return ROUTES[h] ? h : 'main'
}

function pathFor(route) {
  return ROUTES[route] || ROUTES.main
}

const out = document.getElementById('out')
const logEl = document.getElementById('log')
const log = m => { if (logEl) logEl.textContent = m }
const d2 = new D2()

async function render() {
  const route = currentRoute()
  const diagramPath = pathFor(route)
  try {
    console.log('[d2] route', route, '→', diagramPath)
    log('fetching ' + diagramPath + ' …')
    const res = await fetch(diagramPath, { cache: 'no-store' })
    if (!res.ok) throw new Error('HTTP ' + res.status + ' while fetching ' + diagramPath)
    const txt = await res.text()
    const sniff = txt.trim().slice(0, 80).toLowerCase()
    if (sniff.startsWith('<!doctype') || sniff.startsWith('<html')) {
      throw new Error('Fetched HTML instead of .d2 text. Check path: ' + diagramPath)
    }
    log('compiling…')
    const compiled = await d2.compile(txt, { layout: 'elk' })
    log('rendering…')
    const svg = await d2.render(compiled.diagram, { themeID: 0, pad: 24 })
    out.innerHTML = svg

    // Intercept internal router links like "/#storage"
    for (const a of out.querySelectorAll('svg a[href]')) {
      const href = a.getAttribute('href') || ''
      if (href.startsWith('/#')) {
        a.addEventListener('click', (e) => {
          e.preventDefault()
          const target = href.slice(2) || 'main'
          location.hash = '#' + target
        })
      }
      a.setAttribute('target', '_self')
      a.setAttribute('rel', 'noopener')
      a.style.cursor = 'pointer'
    }

    log('ok')
  } catch (e) {
    console.error(e)
    out.innerHTML = `<pre style="color:#b00020;white-space:pre-wrap">${String(e)}</pre>`
    log('error')
  }
}

window.addEventListener('hashchange', render)
render()
