:navigation: header
:order: 10
:nav_title: Studies
:breadcrumb_title: Studies
:title: 3D Temple Porticos & 2D Proportion Studies
:excerpt: 6 canonical Vitruvian temples modeled in 42 individually watertight 3D components (Pycnostyle through Araeostyle plus Book IV Hexastyle Doric 42 M) with interactive WebGL2 explorer and exact 2D diagrams.
:featured_image: /_static/images/vitruvius_six_temples_3d.png
:card_image: /_static/images/vitruvius_six_temples_3d.png

=====================================================
Vitruvian Temples — 3D Component & 2D Studies
=====================================================

.. rubric:: 6 Canonical Temples · 42 Individually Watertight 3D Components · Interactive WebGL2 Explorer

Following Digital Scriptorium content/code separation, executable exact-rational 2D geometry and 3D CAD models live outside the archival folios in ``src/phiarchitect/vitruvius/models/`` and are explored interactively here.

All **6 canonical Vitruvian temples** — the five *Book III* intercolumniation species (*Pycnostyle, Systyle, Eustyle, Diastyle, Araeostyle Tuscan*) plus the *Book IV Ch. 3* **Hexastyle Diastyle Doric (42 M)** temple — are modeled in **full component-level 3D** across **7 individually watertight 2-manifold architectural members** (**42 closed solids**, 83,452 triangles): *Crepidoma & Stylobate, Cella/Pronaos & Doorway, Colonnade Shafts & Bases, Sculpted Capitals, Architrave, Frieze,* and *Cornice, Tympanum & Pediment*.

Interactive 3D Vitruvian Temple Plaza (WebGL2)
----------------------------------------------

Orbit, pan, zoom, drag the **Explode Components** slider, filter any of the 6 canonical temples, switch shading modes (*Travertine / Parts / Clay / Wire*), or click any architectural member in the right panel to isolate and inspect it in 3D:

.. raw:: html

   <div class="vitruvius-3d-viewer" data-temple="all" data-scene="../_static/models/vitruvius_all_temples_webgl.json"></div>

3D Architectural Gallery & Ionic vs. Doric Comparison
-----------------------------------------------------

.. figure:: /_static/images/vitruvius_six_temples_3d.png
   :alt: All Six Canonical Vitruvian Temples Modeled in Component 3D
   :align: center

   **All Six Canonical Vitruvian Temples at Equal Lower Column Diameter (D = 900 mm)** rendered directly from all 42 watertight 3D component solids.

.. figure:: /_static/images/vitruvius_eustyle_vs_doric_3d.png
   :alt: 3D Close-Up Comparison of Book III Eustyle Ionic vs. Book IV Diastyle Doric
   :align: center

   **Book III Eustyle Ionic (18 D) vs. Book IV Hexastyle Doric (42 M)** — direct 3D close-up comparing 24-flute shafts, twin spiral volute capitals, 3-fascia architrave, and dentils against 20-flute baseless Doric shafts, *regulae* & *guttae*, 17 projecting 3D triglyphs, 16 square metopes with *phiale* medallions, mutules, and 1/9-span recessed pediments.

Dedicated Per-Temple 3D Component Studies
-----------------------------------------

Open any temple below for its dedicated interactive WebGL2 studio, 4-panel 3D architectural sheet (3/4 view, orthographic front elevation, exploded 7-component breakdown, and entablature/capital detail), cross-references to *De Architectura*, and standalone per-component ``.obj`` downloads:

.. collection::
   :sort: order
   :layout: cards

Six-Temple Exact Modular & 3D Manifold Summary
----------------------------------------------

.. list-table:: Vitruvius (Books III & IV) Exact Ratios & 3D Manifold Certification (``D = 900 mm``, ``M = D / 2``)
   :header-rows: 1
   :widths: 22 10 14 10 12 22 10

   * - Temple (3D Study)
     - Columns
     - Clear Bay
     - Height
     - Front Width
     - Watertight 3D
     - Full OBJ
   * - :doc:`Pycnostyle <pycnostyle/index>` (Book III.3)
     - 6 (Ionic)
     - ``1½ D``
     - ``10 D``
     - ``13½ D``
     - 7 parts · 16,456 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_pycnostyle.obj>`_
   * - :doc:`Systyle <systyle/index>` (Book III.3)
     - 6 (Ionic)
     - ``2 D``
     - ``9½ D``
     - ``16 D``
     - 7 parts · 16,564 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_systyle.obj>`_
   * - :doc:`Eustyle <eustyle/index>` *(Hermogenes)*
     - 6 (Ionic)
     - ``2¼ D`` / ``3 D``
     - ``9½ D``
     - ``18 D``
     - 7 parts · 16,660 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_eustyle.obj>`_
   * - :doc:`Diastyle <diastyle/index>` (Book III.3)
     - 6 (Ionic)
     - ``3 D``
     - ``8½ D``
     - ``21 D``
     - 7 parts · 16,780 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_diastyle.obj>`_
   * - :doc:`Araeostyle Tuscan <araeostyle/index>` (III.3 / IV.7)
     - 4 (Tuscan)
     - ``3½ D`` (> 3)
     - ``7 D``
     - ``14½ D``
     - 7 parts · 5,036 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_araeostyle.obj>`_
   * - :doc:`Hexastyle Doric 42 M <doric_42m/index>` (IV.3)
     - 6 (Doric)
     - ``5½ M`` / ``8 M``
     - ``14 M``
     - ``42 M`` (``21 D``)
     - 7 parts · 11,956 tris (``0`` open)
     - `OBJ <../_static/models/vitruvius_doric_42m.obj>`_

2D Exact-Rational Diagrams (Books III & IV)
-------------------------------------------

In :doc:`/de_architectura/book_03_temples_ionic/ch03_intercolumniations_columns/index` and :doc:`/de_architectura/book_04_orders_temples/ch03_doric_temples/index`, Vitruvius pairs exact intercolumniation ratios in lower column diameters ``D`` with the Book IV half-diameter Doric modular law (``M = D / 2``, triglyph ``1 M`` + square metope ``3/2 M`` = ``5/2 M`` cycle):

.. figure:: /_static/images/vitruvius_intercolumniation.svg
   :alt: Vitruvius Book III Five Species of Intercolumniation
   :align: center

   **Five Species of Intercolumniation** generated directly from exact ``fractions.Fraction`` ratios by :func:`phiarchitect.vitruvius.models.render_intercolumniation_svg`.

.. figure:: /_static/images/vitruvius_doric_temple.svg
   :alt: Vitruvius Book IV Hexastyle Doric Temple Modular Elevation
   :align: center

   **Hexastyle Diastyle Doric Elevation (42 M)** rendered by :func:`phiarchitect.vitruvius.models.render_doric_temple_svg`.

IngeTrazo BIM & FreeCAD ``maker`` Integration
---------------------------------------------

Every temple and individual architectural component compiles deterministically via :func:`~phiarchitect.vitruvius.models.build_temple_components_3d` and :func:`~phiarchitect.vitruvius.models.build_temple_portico_3d` into closed 2-manifold solids certified by ``verify_watertight(mesh) == (0, 0)``, exporting:

- **42 Individual Component ``.obj`` Files + 6 Full-Temple ``.obj``/``.mtl`` Assemblies** under ``docsrc/_static/models/``
- **Native IngeTrazo 3D Project (All 6 Temples · 42 Components)**: `vitruvius_temples.igz <../_static/models/vitruvius_temples.igz>`_ (generated by ``ingetrazo_3d/build_vitruvius_ingetrazo.py``) & structured BIM/IFC descriptors (``IfcSlab``, ``IfcWall``, ``IfcColumn``, ``IfcBeam``, ``IfcRoof``)
- **FreeCAD ``maker``** exact millimeter coordinate & group specifications under ``docsrc/studies/assets/``.
