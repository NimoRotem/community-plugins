# Take a hardware design through review

Use as much of this workflow as the decision needs. A supplier substitution might need a drawing comparison and one measurement. A new instrument might need mechanical design, a board, firmware timing, thermal analysis, a build plan and bench data. Keep the decision traceable to the same revision across those tools.

## 1. Establish the requirements

Start with the intended use. Who installs the device, what connects to it, what loads or environments will it see, and how will someone service it? Write down the constraints that would change the design. Use the [brief](brief-template.md) if you need a starting point.

For a new design, estimate the quantities most likely to rule out an approach before detailing it. For example, compare a plant monitor's energy budget with its required sampling interval. Check how the enclosure affects the sensor reading. Pick the sealing and service strategy before placing a battery door or a vent.

For an existing design, identify the baseline, variant, proposed change and items that must stay interchangeable. Save a measurement or test on the baseline. Apply the same method and limit to the proposed revision.

## 2. Agree on the interfaces

Keep the native files editable. Decide where each dimension or value is controlled. Record enough to reconstruct the installed condition. The [tool guide](tool-exchange.md) lists the files to bring from each system.

| Interface | Decisions worth recording |
| --- | --- |
| Mechanical | Mounting datums, axes, units, tolerances, material, process, fasteners and assembly order. Allow space for tools, moving parts and service access. |
| Electrical | Rail limits, peak and idle loads, signal levels, pin numbers, return paths, connector orientation and the firmware configuration used in tests. |
| Purchased parts | Manufacturer part number, drawing revision, fitted variant, substitutions and which dimensions come from a model or estimate. |
| Analysis and test | Load cases, constraints, operating conditions, units, acceptance limit, measurement method and uncertainty. |

For example, the [indicator board](new-board/README.md) uses a vertical power header. Its footprint origin is pin 1. A mechanical designer centering the cover opening on that coordinate would miss the pin pair's midpoint by **1.27 mm**. The placement CSV, layout and populated STEP together resolve the ambiguity.

## 3. Author or revise the design

- **Mechanical.** Start with a [parametric part](custom-part.md), a [new assembly](new-assembly.md) or [supplied solids](imported-assembly.md). Separate purchased geometry from features you control. Preserve material, process and tolerance notes alongside neutral exports.
- **Electronics.** Place constrained connectors and mounting features first. Check pin assignments against part data. In KiCad, use the [circuit commands](circuit-authoring.md) for supported edits and the editor for remaining work. Save filled copper, run [electrical and layout checks](board-design.md), inspect excluded rules and export one matching set of board, placement and fabrication files. In other editors keep the equivalent native reports.
- **Integration.** Confirm the installed pose against at least one known dimension and an asymmetric feature. Compare the populated model with the fitted parts list. Account for cables, overhangs and missing bodies. Make the edit in the source tool and export a new revision.

## 4. Test the decision

**Measure the right quantity.** The [fit command](fit.md) measures the shortest distance between solids. For travel, check the space occupied through the motion. Separate intended contacts from required gaps. For a directional dimension, measure along the specified axis. Report nominal dimensions, variation and remaining margin separately.

**Keep the failure.** In the [power connector exercise](indicator-enclosure.md), raising the cover clears the bare board but still blocks plug insertion. Cutting a port solves a different problem. Save the failed comparison so the next reviewer can see why the design changed.

**Check the analysis.** Record model and solver versions, units, materials, load and boundary conditions. Check sensitivity to assumptions and discretization where relevant. Compare with a simple estimate or measured behavior. [Tie the report to its inputs](tool-exchange.md#keep-an-export-or-analysis-tied-to-its-inputs) and rerun the owning tool after relevant changes.

**Test the built unit.** Record the as-built revision, serial or lot, setup, instrument, conditions, readings and uncertainty. A CAD or solver result can inform a prototype decision. To establish performance, test the requirement under its stated conditions. If the bench disagrees with the model, keep both results and investigate the assumptions before changing the limit.

## 5. Prepare the build and close the change

[Reconcile the BOM](procurement.md) with the selected PLM revision, fitted references and exclusions. Compare make quantities, buy quantities, supplier minimums and pack sizes. Review materials, tolerances, inspection features, drawings and fabrication outputs with the intended process in mind. Confirm quote scope, date and availability.

For an assembly, [rebuild the handoff](assembly-designs.md) in a fresh directory. Report which checks repeated, which evidence came from other tools and which decisions remain open. Keep private design files separate from what a supplier needs.

A short review can be enough. Here is the decision for the indicator cover.

| Requirement | Evidence | Disposition |
| --- | --- | --- |
| Bare board clears cover by at least 0.50 mm | Revised cover, 2.437 mm minimum in `access/board-clear/fit.json` | Pass for the exported board |
| Straight insertion clears by at least 0.50 mm | 0.55 mm in `access/plug-clear/fit.json`, including assumed lateral variation | Proceed to prototype if the selected plug meets the envelope |
| Technician can connect and remove power | No mating part selected or bench result | Open. Check latch, tilt, cable clearance and repeated insertion on the first unit |

Return the decision, affected items, evidence and open tests to the team's change process. Keep quote requests local until authorized. Obtain separate approval for purchases and release changes. Safety-critical or regulated work also needs the applicable risk controls, verification records and independent approvals.
