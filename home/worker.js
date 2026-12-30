/**
 * thegameday.zone: the GameDay_stats homepage, plus forwarding for old NFL links.
 *   /                      the homepage
 *   /waivers.html etc.     a small page that carries saved settings over, then goes to nfl.thegameday.zone
 *   anything else          plain permanent redirect to the same path on nfl.thegameday.zone
 */
const NFL = "https://nfl.thegameday.zone";
const OWN = new Set(["/", "/move.js", "/favicon.ico", "/icons/favicon-32.png", "/icons/apple-touch-icon.png"]);

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname.startsWith("www.")) return Response.redirect(`https://${url.hostname.slice(4)}${url.pathname}${url.search}`, 301);
    if (OWN.has(url.pathname)) return env.ASSETS.fetch(request);
    if (/^\/[a-z-]+\.html$/.test(url.pathname) && request.method === "GET") return new Response(forward(url.pathname === "/index.html" ? "/" : url.pathname), { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache" } });
    return Response.redirect(NFL + url.pathname + url.search, 301);
  },
};

// The path is limited to letters, dashes and .html above, so it's safe to print here.
const forward = (path) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GameDay_stats has moved</title>
<link rel="canonical" href="${NFL}${path}"><noscript><meta http-equiv="refresh" content="0;url=${NFL}${path}"></noscript><script src="/move.js"></script>
<script>location.replace(GDMove.link(${JSON.stringify(path)} + location.search + location.hash))</script></head>
<body style="font:16px system-ui;padding:24px"><p>NFL stats moved to <a href="${NFL}${path}">nfl.thegameday.zone</a>.</p></body></html>`;
