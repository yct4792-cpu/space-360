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

## Moon mission (new)

Open the app and press **Start** on the home page, or go to `#mission`.

1. **Earth orbit:** a rotating Earth with moving clouds, city lights on the night side and a thin blue edge. Tap the Moon to plan the route.
2. **Cruise:** watch the route, switch between the cockpit and an outside camera, and slow down or speed up the trip.
3. **Lunar orbit:** choose one of four landing sites (Apollo 11, 15 and 17, or the south pole).
4. **Landing:** hold **Fire engine** to slow down; touching down below 2 m/s is a soft landing. Landing assist is on by default.
5. **On the surface:** walk around and leave footprints, then try the jump experiment: predict, jump, compare with an Earth twin, and read why (h = v²/2g, t = 2v/g). Each step earns a passport stamp saved on the device.
6. **Creator mode:** 9:16 shots with bilingual captions (Earth, Earthrise, landing replay, jump comparison) that can be recorded to a video file.

Keyboard: Space fires the engine, arrows or WASD move, C switches view, J jumps, Enter goes to the next step.
Without WebGL the mission runs as an interactive 2D version. The More page has a low-memory mode for older phones.

| Landing | Cockpit | Jump experiment |
|---|---|---|
| ![](previews/mission-landed.png) | ![](previews/mission-cockpit.png) | ![](previews/mission-jump.png) |

## Real maps

![Real maps](previews/real-maps.png)

Planet surfaces use real maps (Solar System Scope, NASA LRO) listed in `assets/manifest.json`. The "Fetch and verify assets"
GitHub Action downloads them and keeps only files whose SHA-256 and size match. The app loads 2K maps first and streams
4K copies or the 8K originals when you zoom in on a device that can hold them; past the map's resolution it adds
procedural detail. If a map is missing, the app keeps its procedural surfaces. Sources and licences are in `CREDITS.md`.

## Install it as an app

Space 360 is an installable web app (PWA). After the first visit it opens with no internet; only videos and reference pages need a connection.

- **Android (Chrome):** open the site and press **Install** on the card at the top of the home page, or open the menu ⋮ and choose **Install app**.
- **iPhone or iPad (Safari):** tap **Share**, then **Add to Home Screen**.
- **Computer (Chrome or Edge):** press the install icon at the right end of the address bar.

App files: `manifest.webmanifest` (name, icons, shortcuts), `sw.js` (offline copy; it checks the page online first, so updates arrive), and `icons/`.

Surface detail is drawn by code as an illustration, not a real map. Everything is in one file, `index.html`; the 3D uses three.js from a CDN.
