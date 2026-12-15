# Dupin Cyclides

Dupin cyclides as editable primitives for Blender: ring, horn and spindle surfaces.

A Dupin cyclide is a torus deformed so that one side of the tube is thicker than the other. The same formula gives three families of shapes: the **ring** (a smooth, lopsided torus), the **horn** (two horns joined at two pointed tips) and the **spindle** (an apple with a lemon-like part inside). After it is added, the shape stays editable: three sliders and a menu rebuild it in real time.

## Features

- Three kinds of cyclide in one addon: Ring, Horn and Spindle, switched with a single Type menu.
- Size, Thickness and Asymmetry sliders; every position is valid for the chosen kind, so no setting gives a degenerate shape.
- Catalog of 11 sculptural shapes: Smooth Ring, Seashell, Pebble Ring, Bangle; Twin Horns, Cornucopia, Crescent; Apple, Lemon, Lopsided Apple, Sliced Apple.
- Parts: build the main part, the second part, or both (Horn and Spindle).
- Spindle cut: a wedge removed from the outer part shows the inner part; the result is one closed shell.
- Real-time rebuild in the same mesh: name, materials and modifiers are kept; UV map included; up to 384 × 192 segments.
- Math values box with the parameters of the formula; warning for shells that touch at the tips (not manifold).
- Freeze turns the object into an ordinary mesh.
- Interface in English, with Italian translation.

## Requirements

Blender 4.2 LTS or later (also works in Blender 5.x). No external dependencies.

## Installation

- **Blender Extensions:** *Preferences → Get Extensions*, search for *Dupin Cyclides*.
- **From a zip:** download `dupin_cyclides_vX_Y_Z.zip` from the [Releases](../../releases) page, then *Preferences → Add-ons → Install from Disk…* and enable the addon.

Use it from *Add → Mesh → Dupin Cyclides*, or from the 3D Viewport sidebar (N), tab **Dupin**.

## Documentation

User manuals (Italian and English, PDF) are attached to each release; the sources are in [`docs/`](docs/).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

By Drakan.
