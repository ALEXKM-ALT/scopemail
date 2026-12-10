const FORBIDDEN_TAGS = /<\s*\/?\s*(script|iframe|object|embed|form|input|textarea|button|select|style|link|meta|base|svg|math|xmp|noembed|noframes|noscript|template|slot)\b[^>]*>/gi
// Event handlers with their values (onclick="..." etc.) — removed whole,
// otherwise the quoted payload is left behind as attribute debris.
const EVENT_ATTRS = /\son\w+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi
const FORBIDDEN_ATTRS = /\s*(formaction|xlink:href|srcdoc)\s*(=|$)/gi
const FORBIDDEN_PROTOCOLS = /(javascript|vbscript|data)\s*:/gi
// CSS-based attacks inside style="" attributes: expression(), behaviour,
// -moz-binding, and url() pointing at script/data payloads.
const DANGEROUS_STYLE = /expression\s*\(|behaviour\s*:|-moz-binding|url\s*\(\s*["']?\s*(javascript|vbscript|data)\s*:/gi
// Refresh-redirect via <meta http-equiv="refresh" content="0;url=...">
const META_REFRESH = /<\s*meta\b[^>]*http-equiv\s*=\s*["']?\s*refresh[^>]*>/gi
// Whole-block strippers: tags whose *content* must also go (script code,
// CSS text, svg path data would otherwise leak into the message as text).
const BLOCK_ELEMENTS = /<\s*(script|style|svg|math|template)\b[^>]*>[\s\S]*?<\s*\/\s*\1\s*>/gi

export function sanitizeHtml(html) {
  if (!html) return ''
  let sanitized = html
  sanitized = sanitized.replace(META_REFRESH, '')
  sanitized = sanitized.replace(BLOCK_ELEMENTS, '')
  sanitized = sanitized.replace(FORBIDDEN_TAGS, '')
  sanitized = sanitized.replace(EVENT_ATTRS, '')
  sanitized = sanitized.replace(FORBIDDEN_ATTRS, ' ')
  sanitized = sanitized.replace(FORBIDDEN_PROTOCOLS, 'invalid:')
  // Neutralize dangerous CSS inside style attributes without dropping
  // the whole attribute (keeps legit mail formatting intact).
  sanitized = sanitized.replace(/\sstyle\s*=\s*("[^"]*"|'[^']*')/gi, (m) => {
    return DANGEROUS_STYLE.test(m) ? ' ' : m
  })
  return sanitized
}

const REMOTE_URL = /^(https?:)?\/\//i
const IMG_REMOTE = /<\s*img\b([^>]*?)\bsrc\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)([^>]*)>/gi
const BG_ATTR_REMOTE = /\sbackground\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi
const POSTER_REMOTE = /(<\s*(video|audio)\b[^>]*?)\bposter\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi
const MEDIA_SRC_REMOTE = /(<\s*(video|audio|source|track)\b[^>]*?)\bsrc\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi
const STYLE_URL_REMOTE = /url\s*\(\s*["']?\s*((https?:)?\/\/[^)"']+)["']?\s*\)/gi

function unquote(v) {
  return String(v || '').trim().replace(/^["']|["']$/g, '')
}

export function hasRemoteContent(html) {
  if (!html) return false
  // Local references (cid:, data:, blob:) are not remote — drop those
  // tags before testing so they never count as remote content.
  const scrubbed = String(html).replace(/<\s*img\b[^>]*\bsrc\s*=\s*("cid:[^"]*"|'cid:[^']*'|cid:[^\s>]+|"data:[^"]*"|'data:[^']*'|data:[^\s>]+|"blob:[^"]*"|'blob:[^']*'|blob:[^\s>]+)[^>]*>/gi, '')
  // Global regexes are stateful (lastIndex) — reset before each test.
  for (const re of [IMG_REMOTE, BG_ATTR_REMOTE, POSTER_REMOTE, MEDIA_SRC_REMOTE, STYLE_URL_REMOTE]) {
    re.lastIndex = 0
  }
  const found =
    IMG_REMOTE.test(scrubbed) ||
    BG_ATTR_REMOTE.test(scrubbed) ||
    POSTER_REMOTE.test(scrubbed) ||
    MEDIA_SRC_REMOTE.test(scrubbed) ||
    STYLE_URL_REMOTE.test(scrubbed)
  for (const re of [IMG_REMOTE, BG_ATTR_REMOTE, POSTER_REMOTE, MEDIA_SRC_REMOTE, STYLE_URL_REMOTE]) {
    re.lastIndex = 0
  }
  return found
}

/**
 * Block remote content (tracking pixels, beacons) that would phone home
 * the moment a message renders. Returns { html, blocked } where blocked
 * is the number of remote resources neutralized. Unlike Gmail — which
 * loads them through a proxy and still confirms the open — blocked mode
 * makes zero network requests until the user taps "Load images".
 */
export function blockRemoteContent(html) {
  if (!html) return { html: '', blocked: 0 }
  let blocked = 0
  let out = html
  out = out.replace(IMG_REMOTE, (m, before, src, after) => {
    const url = unquote(src)
    if (!REMOTE_URL.test(url)) return m
    blocked += 1
    const alt = /\balt\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/i.exec(before + after)
    const label = alt ? unquote(alt[1]).slice(0, 80) : 'image'
    return `<div class="blocked-remote" data-remote-src="${url.replace(/"/g, '&quot;')}">🖼 ${label} — blocked for privacy</div>`
  })
  out = out.replace(BG_ATTR_REMOTE, (m, v) => {
    if (!REMOTE_URL.test(unquote(v))) return m
    blocked += 1
    return ''
  })
  out = out.replace(POSTER_REMOTE, (m, head) => {
    blocked += 1
    return head
  })
  out = out.replace(MEDIA_SRC_REMOTE, (m, head) => {
    blocked += 1
    return head
  })
  out = out.replace(STYLE_URL_REMOTE, (m, url) => {
    if (!REMOTE_URL.test(url)) return m
    blocked += 1
    return 'url()'
  })
  return { html: out, blocked }
}

export function stripHtml(html) {
  if (!html) return ''
  const div = document.createElement('div')
  div.innerHTML = sanitizeHtml(html)
  return div.textContent || ''
}
