<template>
  <svg
    viewBox="0 0 24 24"
    :width="size"
    :height="size"
    :fill="filled ? 'currentColor' : 'none'"
    :stroke="filled ? 'none' : 'currentColor'"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    v-html="paths[name] || paths['help']"
  ></svg>
</template>

<script setup>
// Offline-safe icon set (inline SVG). Same <MIcon name size filled> API as
// before, but renders with zero font/network dependency.
defineProps({
  name: { type: String, required: true },
  size: { type: Number, default: 20 },
  filled: { type: Boolean, default: false }
})

const L = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`
const PL = (pts) => `<polyline points="${pts}"/>`
const C = (cx, cy, r) => `<circle cx="${cx}" cy="${cy}" r="${r}"/>`

const paths = {
  add: L(12, 5, 12, 19) + L(5, 12, 19, 12),
  add_circle: C(12, 12, 10) + L(12, 8, 12, 16) + L(8, 12, 16, 12),
  all_inbox: PL('22 12 16 12 14 15 10 15 8 12 2 12') +
    '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
  archive: '<polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/>' + L(10, 12, 14, 12),
  arrow_back: L(19, 12, 5, 12) + PL('12 19 5 12 12 5'),
  arrow_downward: L(12, 5, 12, 19) + PL('19 12 12 19 5 12'),
  attach_file: '<path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/>',
  bolt: '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
  check: PL('20 6 9 17 4 12'),
  check_circle: '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>' + PL('22 4 12 14.01 9 11.01'),
  chevron_right: PL('9 18 15 12 9 6'),
  close: L(18, 6, 6, 18) + L(6, 6, 18, 18),
  delete: PL('3 6 5 6 21 6') + '<path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
  dns: '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/>' + L(6, 6, 6.01, 6) + L(6, 18, 6.01, 18),
  draft: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>' + PL('14 2 14 8 20 8') + L(8, 13, 16, 13) + L(8, 17, 13, 17),
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>' + PL('7 10 12 15 17 10') + L(12, 15, 12, 3),
  edit: '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>' +
    '<path d="M18.5 2.5a2.12 2.12 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>',
  error: C(12, 12, 10) + L(12, 8, 12, 12) + L(12, 16, 12.01, 16),
  expand_more: PL('6 9 12 15 18 9'),
  folder: '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>',
  format_bold: '<path d="M6 4h8a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/><path d="M6 12h9a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/>',
  format_italic: L(19, 4, 10, 4) + L(14, 20, 5, 20) + L(15, 4, 9, 20),
  format_list_bulleted: L(8, 6, 21, 6) + L(8, 12, 21, 12) + L(8, 18, 21, 18) + L(3, 6, 3.01, 6) + L(3, 12, 3.01, 12) + L(3, 18, 3.01, 18),
  format_list_numbered: L(10, 6, 21, 6) + L(10, 12, 21, 12) + L(10, 18, 21, 18) +
    '<path d="M4 6h1v4"/><path d="M4 10h2"/><path d="M6 18H4c0-1 2-2 2-3s-1-1.5-2-1"/>',
  format_underlined: '<path d="M6 3v7a6 6 0 0 0 12 0V3"/>' + L(4, 21, 20, 21),
  forward: PL('15 17 20 12 15 7') + '<path d="M4 18v-2a4 4 0 0 1 4-4h12"/>',
  grade: '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
  help: C(12, 12, 10) + '<path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>' + L(12, 17, 12.01, 17),
  image: '<rect x="3" y="3" width="18" height="18" rx="2"/>' + C(8.5, 8.5, 1.5) + PL('21 15 16 10 5 21'),
  inbox: PL('22 12 16 12 14 15 10 15 8 12 2 12') +
    '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>' +
    '<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
  lock: '<rect x="3" y="11" width="18" height="11" rx="2"/>' + '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
  login: '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>' + PL('10 17 15 12 10 7') + L(15, 12, 3, 12),
  picture_as_pdf: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>' + PL('14 2 14 8 20 8'),
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>' + PL('16 17 21 12 16 7') + L(21, 12, 9, 12),
  mail: '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>' + PL('22 6 12 13 2 6'),
  mail_off: '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>' +
    PL('22 6 12 13 2 6') + L(2, 2, 22, 22),
  manage_accounts: C(9, 7, 4) + '<path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2"/>' + L(19, 8, 19, 14) + L(22, 11, 16, 11),
  mark_email_read: PL('22 12 16 12 14 15 10 15 8 12 2 12') +
    '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>' +
    PL('m9 12 2 2 4-4'),
  menu: L(3, 12, 21, 12) + L(3, 6, 21, 6) + L(3, 18, 21, 18),
  more_vert: C(12, 12, 1) + C(12, 5, 1) + C(12, 19, 1),
  notifications: '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>' + '<path d="M13.73 21a2 2 0 0 1-3.46 0"/>',
  person: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>' + C(12, 7, 4),
  print: PL('6 9 6 2 18 2 18 9') + '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>' + '<rect x="6" y="14" width="12" height="8"/>',
  reply: PL('9 17 4 12 9 7') + '<path d="M20 18v-2a4 4 0 0 0-4-4H4"/>',
  reply_all: PL('9 17 4 12 9 7') + PL('15 17 10 12 15 7') + '<path d="M20 18v-2a4 4 0 0 0-4-4h-3"/>',
  save: '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>' +
    PL('17 21 17 13 7 13 7 21') + PL('7 3 7 8 15 8'),
  search: C(11, 11, 8) + L(21, 21, 16.65, 16.65),
  settings: C(12, 12, 3) + '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  star: '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
  strikethrough_s: '<path d="M16 4H9a3 3 0 0 0-2.83 4"/><path d="M14 12a4 4 0 0 1 0 8H6"/>' + L(4, 12, 20, 12),
  sync: PL('23 4 23 10 17 10') + PL('1 20 1 14 7 14') +
    '<path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>',
  tune: L(4, 21, 4, 14) + L(4, 10, 4, 3) + L(12, 21, 12, 12) + L(12, 8, 12, 3) + L(20, 21, 20, 16) + L(20, 12, 20, 3) +
    L(1, 14, 7, 14) + L(9, 8, 15, 8) + L(17, 16, 23, 16),
  verified_user: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>' + PL('9 12 11 14 15 10'),
  block: C(12, 12, 10) + '<path d="M4.9 4.9l14.2 14.2"/>',
  draw: '<path d="M12 20h9"/>' + '<path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>',
  edit_note: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>' + PL('14 2 14 8 20 8') + L(9, 15, 15, 15),
  palette: C(12, 12, 10) + C(8, 10, 1) + C(12, 7, 1) + C(16, 10, 1) + C(9, 15, 1),
  report: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>' + L(4, 22, 4, 15),
  send: L(22, 2, 11, 13) + '<polygon points="22 2 15 22 11 13 2 9 22 2"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  visibility: '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>' + C(12, 12, 3),
  visibility_off: '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>' +
    '<path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>' +
    '<path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/>' + L(1, 1, 23, 23),
  cloud: '<path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/>',
  brand_g: '<text x="12" y="17" text-anchor="middle" font-size="15" font-weight="800" fill="currentColor">G</text>',
  brand_o: '<text x="12" y="17" text-anchor="middle" font-size="15" font-weight="800" fill="currentColor">O</text>',
  brand_y: '<text x="12" y="17" text-anchor="middle" font-size="15" font-weight="800" fill="currentColor">Y</text>',
}
</script>
