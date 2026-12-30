# Space 360 · 太空 360

A bilingual Chinese and English 3D space encyclopedia, built for phones.

**Open it:** https://yct4792-cpu.github.io/space-360/

![Jupiter](previews/jupiter.png)

## What's inside

- **The Sun, all eight planets and Pluto:** turn them, zoom right down to the surface (detail keeps growing as you get closer), tap named places such as Olympus Mons or the Great Red Spot to fly there, and open an "Inside" cutaway of their layers.
- **19 major moons**, each with its own 3D page, how it formed, key numbers and missions. Moon counts follow NASA JPL's list (December 2026).
- **Deep space:** the Milky Way and its satellite galaxies, the Local Group, Andromeda, ray-traced black holes (Sagittarius A*, M87*, Cygnus X-1, Gaia BH3), TRAPPIST-1 and Proxima Centauri.
- **Hands-on labs** where the numbers change what you see: jumping on other worlds, the habitable zone, falling into a black hole, how big the universe is, plus orbits, seasons and an asteroid impact.
- **Videos and reading:** YouTube videos play in the page, and reference pages (NASA, ESA, JPL, Wikipedia) open in a pop-up reader.
- Timeline, globe map of events, stargazing checklist and quiz. Chinese and English, light and dark themes.

| Moon close-up | Saturn's rings | Black hole (M87*) |
|---|---|---|
| ![](previews/moon-closeup.png) | ![](previews/saturn-rings.png) | ![](previews/black-hole.png) |

## Install it as an app

Space 360 is an installable web app (PWA). After the first visit it opens with no internet; only videos and reference pages need a connection.

- **Android (Chrome):** open the site and press **Install** on the card at the top of the home page, or open the menu ⋮ and choose **Install app**.
- **iPhone or iPad (Safari):** tap **Share**, then **Add to Home Screen**.
- **Computer (Chrome or Edge):** press the install icon at the right end of the address bar.

App files: `manifest.webmanifest` (name, icons, shortcuts), `sw.js` (offline copy; it checks the page online first, so updates arrive), and `icons/`.

Surface detail is drawn by code as an illustration, not a real map. Everything is in one file, `index.html`; the 3D uses three.js from a CDN.
