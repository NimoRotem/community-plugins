# Follow a design change across tools

A supplier has a replacement display for a handheld. Purchasing can get it this week. Electrical says the pinout matches. Mechanical needs **0.5 mm** between the panel and the protective window. Can the team approve the substitution?

The [runnable display example](imported-assembly.md) measures **1.0 mm** with the original part and **0.3 mm** with the replacement. Neither model collides. The replacement still fails. That is useful information for the buyer, the enclosure designer and whoever maintains the parts list.

![Window section. The original display leaves 1.0 mm. Its thicker replacement leaves 0.3 mm, below the 0.5 mm limit.](../assets/display-clearance.svg)

Use the same process for a new design or enter at the step that answers your question. A single fit check needs two solids. A complete rebuild needs the editable assembly, its dependencies and acceptance criteria.

## 1. Decide which revision you are reviewing

Write a [short brief](brief-template.md). Identify each part by item number, revision and configuration. Keep native projects editable. Record which dimensions came from a drawing, which you measured and which are provisional. Set a limit and a method for each decision before changing geometry.

For the display, the mounting datum matters as much as the thickness. A panel centered on the old midplane grows toward the window on one side and toward the board on the other. A panel seated on a fixed rear surface moves differently. Inspect a section and record the actual constraint.

## 2. Bring in existing work or author the missing pieces

| Starting point | Next action |
| --- | --- |
| Native mechanical design | Keep the part history in its editor. [Exchange solid STEP](tool-exchange.md), including the correct configuration. Record units, axes, missing features and installation transforms. |
| New mechanical part or product | Author a [single part](custom-part.md) or a [multi-part assembly](assembly-designs.md) from the brief. Keep parameters and intermediate geometry with the source. A [small gauge](new-assembly.md) shows the complete assembly format. |
| Purchased electronics | Get the exact part number, drawing revision, board and component heights, connector access and cable bend requirements. Label estimated envelopes. |
| New or revised PCB | Keep schematic, placement and routed revisions. Follow the KiCad steps below or export the equivalent files from the team's board editor. |
| Analysis or test data | Preserve the input files, conditions, command, result and interpretation. [Record the dependencies](tool-exchange.md#keep-an-export-or-analysis-tied-to-its-inputs) so a later edit is visible. |

### If the design includes a custom board

Start with supply limits, interface signals, outline, mechanical datums and keepouts. Check pin numbers, packages, rotations, decoupling and return paths against the part data. Record the source page and the role of each critical part. Preserve custom libraries and footprint models.

With KiCad, [build an indicator from an empty directory](new-board/README.md) or use the [circuit tools](circuit-authoring.md) on a working copy. They apply specified connections and routing paths. Choose placement, topology and remaining routes in the editor or with a compatible design tool. Keep any router inputs, outputs and manual changes. Reopen the saved design. Compare the netlist with an independent pin table.

Refill and save copper zones. Run [native electrical and layout checks](board-design.md), including schematic parity. Resolve missing connections and inspect exclusions. Export the populated STEP, BOM, placements, fabrication layers and drill files from the same revision. For other editors keep the equivalent native reports and note which checks ran. Preserve this project under `boards/` in an assembly recipe.

## 3. Measure the interface and make the decision

Use [assembly-fit](fit.md) with the actual installed pose. Inspect the closest points, any intersection solids and missing geometry. For a moving control include its travel and play. Keep a measured failure in its own directory.

In the display example the nominal shortfall is **0.2 mm**. Options include changing the mounting seat, moving the window or choosing another panel. Moving the window by exactly 0.2 mm would consume all nominal margin. Check tolerances, deflection, cable routing and the adjacent board before accepting a revision.

Make the edit in the owning design, export a new revision, and rerun the original check. Add critical pairs to `inspection.fits` in a general recipe so the next build measures them again. Preserve both results.

## 4. Follow the change beyond CAD

- **Analysis.** If the seat moved, identify affected loads, contacts or thermal paths. Run the appropriate solver or reviewed script when available. State the input revision, boundary conditions, units, result and margin. Mark an old report as superseded when its assumptions change.
- **Parts and purchasing.** Keep the installed board on one BOM line. Trace a critical reference from schematic pin to footprint, placement, manufacturer part number and supplier code. The [purchasing workbook](procurement.md) separates installed quantities, build lot, minimums and pack rounding. Record drawing revisions, stock dates, source URLs and approved alternates. Leave unknowns open.
- **Release.** Compare the proposed change with the PLM item, revision and affected variants. List which drawings, exports, analyses, quotes and tests need renewal. Check quoted files, stack, quantity, assembly coverage, shipping and tax. Keep requests local until the user authorizes disclosure. Obtain separate approval for orders and changes to released records.

## 5. Give another engineer a result they can reproduce

Build the [assembly handoff](assembly-designs.md), inspect its exploded view and workbook, and rebuild in a fresh directory. Include the source, measurements, vendor files permitted for this recipient, and the comparison result. The mechanical rebuild repeats modeled checks and verifies recorded files. Rerun native board checks, external calculations and physical tests separately where needed.

End the review with a decision, its evidence and the next test. For example, “Hold the replacement display. The measured gap is 0.3 mm against a 0.5 mm minimum. Check a revised window seat at worst-case stack height before changing the approved parts list.”
