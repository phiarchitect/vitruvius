:navigation: header
:order: 10
:nav_title: Studies
:breadcrumb_title: Studies

=====================================================
Vitruvian Proportions, Intercolumniations & 3D Models
=====================================================

.. rubric:: Exact Rational 2D Geometry & Watertight 3D Temple Portico Models (Books I, III & IV)

Five Species of Intercolumniation (Book III, Ch. 3)
---------------------------------------------------

In :doc:`/de_architectura/book_03_temples_ionic/ch03_intercolumniations_columns/index`, Vitruvius defines five exact rational colonnade spacings in lower column diameters ``D``, pairing wider sunlit intervals with stockier shafts to counteract optical thinning. Modeled with exact :class:`fractions.Fraction` arithmetic in :mod:`phiarchitect.vitruvius.models.intercolumniation`:

.. list-table::
   :header-rows: 1
   :widths: 16 14 14 14 18 24

   * - Species
     - Side Clear
     - Center Clear
     - Column Height
     - 4 / 6-Col Front
     - Architrave Tectonics
   * - **Pycnostyle**
     - ``3/2 D`` (1½)
     - ``3/2 D`` (1½)
     - ``10 D``
     - ``8½ D`` / ``13½ D``
     - Stone / Marble
   * - **Systyle**
     - ``2 D``
     - ``2 D``
     - ``19/2 D`` (9½)
     - ``10 D`` / ``16 D``
     - Stone / Marble
   * - **Eustyle** *(Hermogenes)*
     - ``9/4 D`` (2¼)
     - ``3 D``
     - ``19/2 D`` (9½)
     - ``11½ D`` / ``18 D``
     - Stone / Marble (ideal canon)
   * - **Diastyle**
     - ``3 D``
     - ``3 D``
     - ``17/2 D`` (8½)
     - ``13 D`` / ``21 D``
     - Stone (architrave fracture risk)
   * - **Araeostyle**
     - ``7/2 D`` (> 3)
     - ``7/2 D`` (> 3)
     - ``8 D``
     - ``14½ D`` / ``23½ D``
     - Continuous timber beams

.. figure:: ../_static/images/vitruvius_intercolumniation.svg
   :alt: Vitruvius Book III Five Species of Intercolumniation
   :align: center

   **Five Species of Intercolumniation** generated directly from exact rational ratios by :func:`phiarchitect.vitruvius.models.render_intercolumniation_svg`.

Doric Triglyph–Metope Modular Law (Book IV, Ch. 3)
--------------------------------------------------

Vision-verified from Morgan (1914) folios ``0084``–``0087`` (:doc:`/de_architectura/book_04_orders_temples/ch03_doric_temples/index`), Vitruvius resolves the classical Doric corner conflict using half-diameter module ``M = D / 2`` with one triglyph (``1 M``) + one square metope (``3/2 M × 3/2 M``) forming a ``5/2 M`` rhythmic cycle:

- **Diastyle (2 intervening side / 3 intervening central triglyphs):** Side axial bay = ``15/2 M``, central axial bay = ``10 M`` → Tetrastyle = **``27 M``**, Hexastyle = **``42 M``**.
- **Systyle Monotriglyphic (1 side / 2 central):** Side axial bay = ``5 M``, central axial bay = ``15/2 M`` → Tetrastyle = **``19½ M``**, Hexastyle = **``29½ M``**.

.. figure:: ../_static/images/vitruvius_doric_temple.svg
   :alt: Vitruvius Book IV Hexastyle Doric Temple Modular Elevation
   :align: center

   **Hexastyle Diastyle Doric Elevation (42 M)** rendered by :func:`phiarchitect.vitruvius.models.render_doric_temple_svg`.

Watertight 3D Temple Portico Solids (IngeTrazo IFC & FreeCAD)
-------------------------------------------------------------

:mod:`phiarchitect.vitruvius.models.temple_3d` compiles any Vitruvian intercolumniation species and even column count (4, 6, or 8 columns) into a closed, oriented 2-manifold 3D temple portico mesh certified by :func:`~phiarchitect.vitruvius.models.verify_watertight` (``unpaired_edges == 0`` and ``non_manifold_edges == 0``):

- **3-Stepped Crepidoma / Stylobate** (``IfcSlab``)
- **Tapered Colonnade** with Vitruvius Book III Ch. 3.12 height-dependent optical diminution (``IfcColumn``)
- **Continuous Entablature** — architrave, frieze & cornice (``IfcBeam``)
- **1/9-Span Triangular Pediment** per Book III Ch. 5.12 (``IfcRoof``)

Exports natively to **Wavefront ``.obj``** (:func:`~phiarchitect.vitruvius.models.export_obj`), **IngeTrazo BIM/IFC JSON** (:func:`~phiarchitect.vitruvius.models.export_ingetrazo_ifc_spec`), and **FreeCAD ``maker``** specs (:func:`~phiarchitect.vitruvius.models.export_freecad_maker_spec`).
