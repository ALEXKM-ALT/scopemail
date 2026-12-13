# scopemail tokens

Source of truth for implementation: `frontend/static/css/scopemail-variables.css` (prefix `--scopemail-`). The redesign uses the scopemail token set. Values that differ from what ships today are marked **change**; update the variable, never the template.

## Colour

| Role | Redesign value | CSS variable | Today | Note |
| --- | --- | --- | --- | --- |
| Primary | #1a56db | `--scopemail-color-primary` | #1A56DB | same |
| Primary hover | #3b6fe8 on light fills, #1648c0 on solid buttons | `--scopemail-color-primary-hover` | #1648c0 | keep #1648c0 for solid buttons |
| Primary tint | #e8f0fe | `--scopemail-color-primary-tint` | #EFF6FF | **change** (active nav, info, selected) |
| Primary subtle | #f0f4ff | `--scopemail-color-primary-subtle` | #F0F4FF | row hover, active step row |
| Brand navy | #0f2b5b | `--scopemail-color-brand` | #0F2B5B | wordmark, public headlines, marks |
| Text | #111827 | `--scopemail-color-text-primary` | #111827 | |
| Text secondary | #374151 | `--scopemail-color-text-secondary` | #374151 | |
| Text muted | #656d7a | `--scopemail-color-text-muted` | #6B7280 | **change** (4.7:1 on surface-2) |
| Border | #d1d5db | `--scopemail-color-border` | #D1D5DB | inputs, cards |
| Divider | #e5e7eb | `--scopemail-color-border-light` | #E5E7EB | inside cards |
| Page | #f9fafb | `--scopemail-color-surface-1` | #F9FAFB | |
| Subtle surface | #f3f4f6 | `--scopemail-color-surface-2` | #F3F4F6 | idle pill, code block, table header alt |
| Card | #ffffff | `--scopemail-surface-container-lowest` | #ffffff | |
| Success | #059669 fill, #047857 text | `--scopemail-color-success` | #059669 | add `--scopemail-color-success-text: #047857` |
| Warning | #d97706 fill, #b45309 text | `--scopemail-color-warning` | #D97706 | add `--scopemail-color-warning-text: #b45309` |
| Danger | #dc2626 fill, #b91c1c text | `--scopemail-color-danger` | #DC2626 | add `--scopemail-color-danger-text: #b91c1c` |
| Tints | #d1fae5 / #fef3c7 / #fee2e2 | `--scopemail-color-*-tint` | same | |

Status pill text uses the darker `*-text` values so it clears 4.5:1 on its tint. Fills (dots, buttons) use the base colour.

## Type

| Style | Size / weight | Variable | Today |
| --- | --- | --- | --- |
| Page title | 20 / 600 | `--scopemail-font-size-page-title` (add, 1.25rem) | h1 18px **change** |
| Panel title | 15 / 600 | `--scopemail-font-size-h2` | 15px |
| Body | 13-14 / 400 | `--scopemail-font-size-body` | 13px |
| Label | 13 / 500 | `--scopemail-font-size-body` + medium | 12px **change** |
| Caption | 12 / 400 | `--scopemail-font-size-body-small` | 12px |
| Overline | 11 / 600, +0.08em, caps | `--scopemail-font-size-overline` | 11px |
| Mono data | 12-13 / 500 | `--scopemail-font-mono` | |
| Public hero | 30-46 / 700, -0.02em | `--scopemail-font-size-4xl` and up | |

Minimum readable size is 12 px. Nothing below that except the 11 px overline.

## Space, shape, elevation

- Spacing: 4 px grid. Common stops 4, 8, 12, 16, 20, 24, 32, 48, 64 (`--scopemail-space-*`).
- Radius: controls and cards 8 (`--scopemail-radius-lg`; **change** buttons and inputs from 6 to 8), pills 5 (add `--scopemail-radius-badge`), dialogs and auth cards 12, avatars full.
- Control heights: 30 sm (inline), 36 default, 40 forms on auth and wizard, 44 landing CTAs.
- Elevation: only floating layers. Menus `0 4px 12px rgba(0,0,0,.10), 0 2px 4px rgba(0,0,0,.06)`. Dialogs `0 8px 24px rgba(0,0,0,.12), 0 4px 8px rgba(0,0,0,.08)`. Restore these as `--scopemail-shadow-2` and `--scopemail-shadow-3`; keep `-1` and `-4` at `none` for cards and toasts.
- Focus ring: 2 px `--scopemail-color-primary` outline, 2 px offset, on every control.

## Layout

Sidebar 208 / rail 52, header 48, nav item 32, footer 32, content max 1280, page gutter 24 (16 on phones), section gap 12, page title 18, hero padding 64-72.

## Themes

Light is the shipped theme. Dark and high-contrast follow the scopemail token pairs (primary #3b82f6 / #1e3a8a, surface-1 #111827 / #ffffff, on-primary #111827 / #ffffff). Never write a literal colour that would not survive a theme swap; always go through a variable.
