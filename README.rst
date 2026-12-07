==========================================================
Marcus Vitruvius Pollio — *De Architectura* (Books I, III, IV)
==========================================================

Digital Scriptorium Book Codex and exact 2D/3D parametric geometry engine for **Vitruvius's *De Architectura*** (*The Ten Books on Architecture*, ca. 30–15 BCE) under ``phiarchitect``.

Highlights
----------

- **100 Vision-Verified Archival Folios & 17 Dark-Plate Drawings:** Unites **Andrea Palladio's 1567 Venetian architectural woodcut frontispiece** (McGill Blackader-Lauterman ``NA2515 .V815 1567``) with **Morris Hicky Morgan & Herbert Langford Warren's 1914 Harvard illustrated edition** (``vitruviustenbook00vitruoft``, LCC ``NA2515 .V7 1914``) across **Book I** (*Principles, Triad & Wind Rose*), **Book III** (*Symmetry, Five Intercolumniations & Ionic Order vs. Vignola*), and **Book IV** (*Corinthian, Doric Triglyph Module & Tuscan/Circular Temples*).
- **Exact Rational 2D Models:** ``phiarchitect.vitruvius.models.intercolumniation`` verifies Vitruvius's exact Eustyle front widths (``11½``, ``18``, ``24½ D``), Book III.3.12 optical shaft diminution, Book IV.3 Doric modular sums (``27``, ``42``, ``19½``, ``29½ M``), and Book I.6 Eight-Wind street directions, generating static 5-layer ``.euclid-graphic`` SVGs.
- **Watertight 3D Temple Porticos:** ``phiarchitect.vitruvius.models.temple_3d`` builds closed 2-manifold 3D temple porticos (``unpaired_edges == 0``) for all five intercolumniation species, exporting Wavefront ``.obj``, **IngeTrazo** IFC JSON, and **FreeCAD ``maker``** specs.

Quick Verification
------------------

.. code-block:: bash

   pytest tests
   ruff check src tests demos
   publish assemble --check
   publish audit-book --strict
   publish build --clean
