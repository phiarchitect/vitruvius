:order: 5
:nav_title: Araeostyle Tuscan
:breadcrumb_title: Araeostyle Tuscan
:title: Araeostyle Tuscan Timber-Beam Portico — 3D Component Study
:featured_image: /_static/images/vitruvius_3d_araeostyle.png
:card_image: /_static/images/vitruvius_3d_araeostyle.png
:excerpt: Book III Ch. 3 & Book IV Ch. 7 broad Etrusco-Italic tetrastyle temple (3½ D wide bays, continuous timber architrave beams, smooth 7 D Tuscan columns, deep overhanging eaves) in 7 watertight 3D components.

============================================================
Araeostyle Tuscan Timber-Beam Portico — 3D Component Study
============================================================

.. rubric:: Araeostylos & Tuscanicum · Wide Timber Architraves (``3½ D`` Clear · ``7 D`` Tuscan Columns · ``14½ D`` Tetrastyle Front) · 7 Watertight 3D Components (5,036 Triangles)

Cross-linked directly to :doc:`/de_architectura/book_03_temples_ionic/ch03_intercolumniations_columns/index` and :doc:`/de_architectura/book_04_orders_temples/ch07_09_tuscan_circular_altars/index`. Every component below is compiled from Vitruvius's *Araeostyle* and *Tuscan Temple* rules at ``D = 900 mm`` (``13,050 mm`` front width) and certified strictly watertight (``unpaired_edges == 0``).

Interactive 3D Temple Explorer (WebGL2)
---------------------------------------

.. raw:: html

   <div class="vitruvius-3d-viewer" data-temple="araeostyle" data-scene="../../_static/models/vitruvius_araeostyle_webgl.json"></div>

3D Studio Render — Assembled, Elevation, Exploded & Detail Views
----------------------------------------------------------------

.. figure:: /_static/images/vitruvius_3d_araeostyle.png
   :alt: Vitruvius Araeostyle Tuscan Timber-Beam Portico 4-Panel 3D Study Sheet
   :align: center

   **Araeostyle Tuscan 3D Architectural Sheet**: assembled 3/4 view (top left), tetrastyle orthographic elevation (bottom left), vertically exploded 7-component breakdown (top right), and overhanging timber eave/Tuscan capital close-up (bottom right).

Architectural Highlights
------------------------

- **Timber Architrave Tectonics**: Beyond ``3 D`` clear spacing (*Araeostyle*, modeled at ``3½ D``), stone lintels fracture under their own weight — forcing continuous paired wooden architrave beams (*trabes compactiles*) as in Rome's Capitoline Temple and the Temple of Ceres by the Circus Maximus.
- **Book IV Ch. 7 Tuscan Order**: Four stout, smooth unfluted columns standing ``7 D`` tall with simple torus-plinth bases and three-part Tuscan capitals (necking, bold ovolo echinus, and square abacus).
- **Deep Overhanging Eaves & Low Pediment**: Deep projecting eaves shelter the wide tetrastyle pronaos and framed Book IV Ch. 6 cella portal beneath a recessed tympanum and terracotta-style acroteria plinths.

All 7 Modeled 3D Components & Downloads
---------------------------------------

.. list-table:: Individual Watertight 3D Components (Top to Bottom · ``D = 900 mm``)
   :header-rows: 1
   :widths: 22 18 22 14 12 12

   * - Component
     - Latin Term
     - Vitruvius Reference
     - Triangles
     - IFC Class
     - 3D File
   * - **Cornice, Tympanum & Pediment**
     - *Corona & Fastigium*
     - Book IV, Ch. 7.5
     - 116 (``0`` open)
     - ``IfcRoof``
     - `OBJ <../../_static/models/araeostyle/cornice_pediment.obj>`_
   * - **Frieze (Zoöphorus)**
     - *Zophorus*
     - Book III, Ch. 3.5 & IV.7
     - 12 (``0`` open)
     - ``IfcBeam``
     - `OBJ <../../_static/models/araeostyle/frieze.obj>`_
   * - **Architrave (Timber Beams)**
     - *Trabes Compactiles*
     - Book III, Ch. 3.5 & IV.7
     - 24 (``0`` open)
     - ``IfcBeam``
     - `OBJ <../../_static/models/araeostyle/architrave.obj>`_
   * - **Sculpted Capitals**
     - *Capitula*
     - Book IV, Ch. 7.3
     - 1,128 (``0`` open)
     - ``IfcColumn``
     - `OBJ <../../_static/models/araeostyle/colonnade_capitals.obj>`_
   * - **Colonnade Shafts & Bases**
     - *Scapi & Spirae*
     - Book IV, Ch. 7.2–3
     - 3,528 (``0`` open)
     - ``IfcColumn``
     - `OBJ <../../_static/models/araeostyle/colonnade_shafts.obj>`_
   * - **Cella, Pronaos & Doorway**
     - *Cella, Pronaos & Ostium*
     - Book IV, Ch. 7.1–2
     - 192 (``0`` open)
     - ``IfcWall``
     - `OBJ <../../_static/models/araeostyle/cella_pronaos.obj>`_
   * - **Crepidoma & Stylobate**
     - *Crepidoma / Stylobates*
     - Book III, Ch. 4.4
     - 36 (``0`` open)
     - ``IfcSlab``
     - `OBJ <../../_static/models/araeostyle/crepidoma.obj>`_

Full-Temple 3D Assemblies & CAD Exports
---------------------------------------

- **Complete Assembled Temple (7 Named Groups)**: `vitruvius_araeostyle.obj <../../_static/models/vitruvius_araeostyle.obj>`_ · `vitruvius_araeostyle.mtl <../../_static/models/vitruvius_araeostyle.mtl>`_
- **WebGL2 Scene Bundle**: `vitruvius_araeostyle_webgl.json <../../_static/models/vitruvius_araeostyle_webgl.json>`_
- **IngeTrazo BIM / IFC & FreeCAD Specs**: ``docsrc/studies/assets/vitruvius_araeostyle_ingetrazo.json`` · ``vitruvius_araeostyle_freecad.json``
