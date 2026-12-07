# Roadmap — `phiarchitect/vitruvius`

## Wave 1B (Completed — `v0.1.0`)
- [x] Dual primary archival witnesses harvested (Morgan–Warren 1914 `vitruviustenbook00vitruoft` + Barbaro–Palladio 1567 McGill `NA2515 V815 1567`).
- [x] Full Book Codex (`:layout: book`) across **Front Matter**, **Book I** (Principles, Triad, Eight-Wind Rose), **Book III** (Human Symmetry, Five Intercolumniations, Ionic Order vs. Vignola), and **Book IV** (Corinthian, Doric Triglyph Module, Doorways, Tuscan & Circular Temples) — 100 folios, 17 dark-plate crops, 17 units.
- [x] Exact `Fraction` 2D models (`models/intercolumniation.py`) + static 5-layer `.euclid-graphic` SVGs.
- [x] Watertight 3D parametric temple portico engine (`models/temple_3d.py`, `unpaired_edges == 0`) exporting `.obj`, IngeTrazo BIM/IFC JSON, and FreeCAD `maker` specs.

## Wave 2 (Planned)
- [ ] **Book V**: Public Buildings, Forum, Basilica, and Acoustic Theatre Resonance (*echea* bronze vessels, bridging to `harmonic-resonance/orders`).
- [ ] **Book VI**: Domestic Architecture, Climate Orientation, and Atrium/Peristyle Symmetry.
- [ ] **Books II & VII–X**: Masonry & Concrete Materials, Wall Plaster/Pigments, Aqueducts, Analemma Sundials (bridging to `geometor`), and Siege/Hydraulic Machines.
- [ ] Full parallel Latin track (`la.rst`) aligned with Valentin Rose (1899) and Barbaro (1567) Italian commentary plates.
