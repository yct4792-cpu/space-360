# Credits and licences

## Maps/ — Solar System Scope (INOVE)
Textures from https://www.solarsystemscope.com/textures/ under Creative Commons Attribution 4.0 International
(https://creativecommons.org/licenses/by/4.0/). The image files are unmodified. Space 360 makes resized 4K copies
and lossless PNG copies of TIFF files in `assets/build/`, and the app combines maps with lighting and procedural
detail at render time. Colours are adjusted and gaps may be artistically filled by the source.
Ceres and Haumea maps are fictional visualizations. Files named 8k for the Sun, Saturn and Jupiter are 4096 x 2048.

## Lunar/ — NASA Scientific Visualization Studio
CGI Moon Kit by Ernie Wright, https://svs.gsfc.nasa.gov/4720/ , from LRO LOLA (elevation) and LROC (colour).
Elevation: unsigned 16-bit, metres above the 1737.4 km reference radius = (raw - 20000) x 0.5.
Space 360 splits it into lossless tiles; terrain exaggeration is a separate setting. Small details such as rocks,
footprints and pebbles are original procedural geometry, not data.

## Images/ — NASA Image and Video Library
https://www.nasa.gov/nasa-brand-center/images-and-media/ . Used as an educational reference collection
(composition and lighting reference for original 3D scenes, and labelled reference photos). See each record's page
for mission teams, photographers and partners, and keep the original credit line when reusing an image.
Colour and scale may be illustrative. NASA does not endorse Space 360. Logos, identifiable people and third-party
content may need separate clearance; check each item before any commercial use or promotion.

## Code
three.js (MIT). Spacecraft, astronaut, cockpit and landing-site geometry are original to Space 360.

## What is simulated
Distances in the Earth to Moon journey use an adjusted scale and travel is sped up. Planet interiors are
inferred from gravity, seismic and model data. Black hole images, surface close-ups and the cinematic camera are
artistic simulations based on physics, not photographs.
