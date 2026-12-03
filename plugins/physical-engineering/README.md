# Physical Engineering for Codex

Use Codex to carry a design change across mechanical CAD, PCB layout, simulation, sourcing and product lifecycle management (PLM). Start with a brief or bring the files your team already works in. Keep the editable designs, the reasons for each decision and the checks another engineer can repeat.

For example, a replacement connector can pass every PCB design rule and still hit the lid. Ask Codex to measure the installed gap, show the collision, compare a revised layout and trace the replacement into the bill of materials (BOM). If an analysis used the old board, Codex can flag the changed input before someone signs off on the report.

**[Follow a design change](references/product-workflow.md)** · **[See what each tool exchanges](references/tool-exchange.md)** · **[Install](#install)**

## Start with the question you have

| What you have | What Codex can do |
| --- | --- |
| A part to design | [Build a parametric model](references/custom-part.md), export STEP and STL, and check dimensions, bores, keepouts and mass against a saved brief. |
| A housing and a board from different tools | Inspect the exported bodies, then [measure installed fit](references/fit.md) between two STEP files. Open the interference solid in CAD. [Repeat the FreeCAD, Onshape and Altium file checks](references/step-examples.md). |
| A board to design or revise | [Work in a native KiCad project](references/circuit-authoring.md), check connections and routing, then [export](references/board-design.md) fabrication files, placements and a populated STEP. |
| A PLM export, supplier change or analysis result | [Track the files behind a decision](references/tool-exchange.md). Record a model, script and report together. Find which recorded files changed before reusing the result. |
| A product to build | [Assemble and verify parts](references/assembly-designs.md), explore an exploded view, and [trace fitted quantities to purchase quantities](references/procurement.md) in a workbook and draft quote request. Rebuild from the handoff in a fresh directory. |

Keep editing in the tool that owns each design. KiCad has dedicated commands. FreeCAD, Onshape and Altium Designer can contribute **exported geometry**. Keep their native files or document versions for the next edit. Bring simulation, PLM and supplier data in as selected files, with any scripts used to transform them. The [exchange guide](references/tool-exchange.md) explains which checks run automatically and where a person or another tool takes over.

[![A supplier substitution in a handheld. Both displays fit without collision, but the replacement misses the clearance requirement.](assets/display-clearance.svg)](references/imported-assembly.md)

[Run the display comparison](references/imported-assembly.md) from a parts row and a STEP model. The assembly rebuild repeats the gap measurement.

## Try it in Codex

Select **Physical Engineering** in Codex and open the project folder. Start from a brief or pick up an existing design at any of these steps.

**Design** a handheld console around parts you already have.

```text
Use $engineer-subsystem. Build a handheld around the display drawing,
button travel and board outline in this folder. Keep the connector
accessible. Show the editable shell, the installed stack and the smallest
gap. Flag any dimensions you had to assume.
```

**Verify** a change across two editors.

```text
Use $verify-engineering-design. Our plant monitor lid is in Onshape and
the populated board came from KiCad. Compare both board revisions against
the exported lid at the mounting datums. We need 0.5 mm above the tallest
part. Show me where the gap is tightest and which packages lack models.
```

**Hand off** a revision another engineer can reproduce.

```text
Use $prepare-engineering-handoff. Reconcile the fitted parts with the PLM
export and supplier pack sizes for 20 units. Rebuild the assembly. Tell me
which checks you reran, which reports came from others and what still
needs bench testing. Keep the supplier request local.
```

## Install

For the published plugin, add the community marketplace and install Physical Engineering. Skip the first command if the marketplace already includes this package. To try a change under review, replace `main` with its commit SHA.

```sh
codex plugin marketplace add openai/community-plugins --ref main \
  --sparse .agents/plugins --sparse plugins/physical-engineering
codex plugin add physical-engineering@community-plugins
codex plugin list --marketplace community-plugins --json
```

Start a fresh Codex session. For a local checkout, use `codex plugin marketplace add /absolute/path/to/community-plugins` as the first command instead. See the [repository instructions](https://github.com/openai/community-plugins#add-it-to-codex) for the Desktop flow. For shell commands set `PE_PLUGIN` to the directory containing this README and `scripts/` in the version you are using.

Install only what the task needs. See [compatibility and test coverage](references/compatibility.md).

- **Check recorded files** with the Python standard library using `scripts/exchange.py`.
- **Measure solids or build CAD** with the [pinned local runtime](references/assembly-designs.md#prepare-the-runtime-once). The tested target is Apple silicon macOS, Python 3.14 and uv. Setup installs build123d and Text-to-CAD dependencies. The [Text-to-CAD editor tools](https://github.com/earthtojake/text-to-cad/blob/v0.10.3/docs/install.md) have their own optional Codex setup.
- **Edit or check a native board** with a separate [KiCad installation](references/board-design.md). You can measure an already exported STEP without installing the board editor.

### First measurement

With the CAD runtime ready, try two solids already exported in the same installed coordinates. Use a new output directory and your actual clearance requirement.

```sh
python3 "$PE_PLUGIN/scripts/engineering.py" inspect-step board.step
python3 "$PE_PLUGIN/scripts/engineering.py" assembly-fit lid.step board.step fit-01 --min-mm 0.5
```

Read `fit-01/fit.json` and open `fit-01/fit.step`. Compare the inventory with the fitted parts list. A missing model cannot collide. A failed clearance keeps its measurements. A collision also produces `interference.step`. If the files have different origins, [supply the installation transform](references/fit.md).

## Worked examples

| Start here | What you can repeat |
| --- | --- |
| [Handheld display and window](references/imported-assembly.md) | Bring a supplied solid into a new assembly, check the gap and rebuild with the original inputs. |
| [Two-piece gauge](references/new-assembly.md) | Write a complete assembly from an empty directory and measure a slot between two printable parts. |
| [Indicator PCB](references/new-board/README.md) | Create an editable schematic and board, resolve open connections and inspect the exported files. |
| [Sensor enclosure](references/assembly-designs.md) | Copy a working recipe with `assembly-init`, inspect the housing and board, and substitute your interfaces. |
| [Lantern 65 film](https://github.com/openai/community-plugins/tree/main/docs/media/physical-engineering/lantern-65) | Follow a custom board from schematic to frame clearance and a supplier quote. The [Whoop 65 recipe](references/whoop-65.md) uses purchased board envelopes. The [tray exercise](references/session-guide.md) has its own inspection rules. |

For new single-part studies, `init` now defaults to `mechanical-part`. Select `--profile drone-module` explicitly for the tray exercise. For a new multi-part product, use the [general assembly recipe](references/assembly-designs.md). Existing studies retain their saved profile.

<a id="data-flow-and-scope"></a>

## Permissions

The plugin reads and writes local project, runtime and delivery files. CAD setup downloads pinned dependencies. Builds execute Python, native tools and reviewed project code. Inspect received source, shell scripts, libraries and executables before running them. The CAD backend uses local state and disables upstream telemetry. Codex still uses the model provider and policies configured by its host.

If an assembly recipe contains `inputs/`, review that directory and set `"include_inputs": true` in `assembly.json` to package it. Review the delivery before sharing it. Editable sources, analysis inputs, native board files, supplier terms, logs and viewer links can contain sensitive information. Treat viewer URL tokens as credentials. A quote request is prepared locally. Get approval before disclosure and separate approval before purchase or release.

A passing check covers the specified files, models and limits. Physical fit, electrical performance, environmental tests and any regulated product approvals need their own evidence.

## Development

From the repository root, set `PE_RUNTIME` to the prepared runtime, export `PE_PYTHON="$PE_RUNTIME/bin/python"`, and run `npm run test:physical-engineering`. See the [test guide](https://github.com/openai/community-plugins/tree/main/tests/physical-engineering) for native prerequisites and skips.

[Apache 2.0](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
