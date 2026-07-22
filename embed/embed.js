/**
 * Loreo embed widget — vanilla JS, no dependencies.
 *
 * Usage on any site:
 *   <script src="https://your-host/embed.js" data-site="my-museum" async></script>
 *
 * Responsibilities (M4 — TODO(you)):
 *   - Read data-site from the script tag.
 *   - Fetch GET /config/{site_id} -> persona name, avatar, greeting, theme.
 *   - Render a bottom-corner bubble inside a Shadow DOM (host CSS can't leak in,
 *     ours can't leak out).
 *   - On question: POST /chat with {site_id, question, page_path: location.pathname},
 *     stream the SSE answer token by token, then render citation links
 *     (text-fragment URLs open the source page with the quote highlighted).
 *   - Never handle any secret. This file is public by definition.
 */

// TODO(you): M4
