# `phiarchitect/vitruvius` — Agent Context

Digital Scriptorium Book Codex (`:layout: book`) and parametric 2D/3D modeling companion for **Marcus Vitruvius Pollio's *De Architectura*** (*The Ten Books on Architecture*, ca. 30–15 BCE).

## Architecture
- **Archival Sources (`resources/de_architectura/`)**:
  - `structure_map.json`: Declarative book root (`:type: book`, `:navigation: header`, `:order: 1`, `:nav_title: De Architectura`), 4 containers (`front_matter`, `book_01_principles`, `book_03_temples_ionic`, `book_04_orders_temples`), and 100 folios (`0001` Barbaro–Palladio 1567 woodcut frontispiece; `0002`–`0100` Morgan & Warren 1914 Books I, III, IV).
  - Raw reference PDFs in `resources/de_architectura/pdfs/` are strictly git-ignored.
- **Deterministic Assembler (`src/phiarchitect/vitruvius/assemble.py`)**:
  - Single-edition `assemble_edition(repo_root, *, write=True, notes_only=False)` compiled via `publish assemble`.
- **Executable 2D & 3D Models (`src/phiarchitect/vitruvius/models/`)**:
  - `intercolumniation.py`: Exact `Fraction` Five Intercolumniations (`Pycnostyle`, `Systyle`, `Eustyle` 11.5/18/24.5 D, `Diastyle`, `Araeostyle`), Book III.3.12 shaft diminution, Book IV.3 Doric modular sums (`27`, `42`, `39/2`, `59/2 M`), Book I.6 Eight-Wind Rose, and static 5-layer `.euclid-graphic` SVGs.
  - `temple_3d.py`: Watertight 2-manifold (`verify_watertight == (0, 0)`) 3D temple portico generator exporting Wavefront `.obj`, IngeTrazo BIM/IFC JSON, and FreeCAD `maker` specs.

## Verification Gates (Offline Python 3.13)
1. `pytest tests`
2. `ruff check src tests demos`
3. `publish assemble --repo . --check`
4. `publish audit-book --repo . --strict`
5. `publish folio-links --repo .`
6. `publish build --repo . --clean` (0 warnings; verify `De Architectura` first in `<header>`).
