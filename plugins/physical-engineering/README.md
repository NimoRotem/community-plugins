# Physical Engineering for Codex

Design hardware in Codex, from a brief through editable CAD, a routed board and a bill of materials (BOM). If you already have a design, start with the part that changed. Give Codex the models, analysis scripts, supplier records and test results so it can trace what needs another look.

**[Install and try it](#install)** · **[Work across tools](references/tool-exchange.md)** · **[Take a design through review](references/product-workflow.md)**

## Will the power plug actually fit?

In the [indicator board walkthrough](references/new-board/README.md), Codex wires a circuit, routes three connections and checks the saved design in KiCad. The board passes. Raising the cover gives the pins enough clearance. The technician still cannot plug in power from above.

[![Section through the power header. Raising the cover still blocks insertion. A port clears the assumed plug path by 0.55 mm.](assets/connector-access.svg)](references/indicator-enclosure.md)

[Follow J1 from the schematic into the cover design](references/indicator-enclosure.md). Use the populated STEP and placement data to locate the pins, cut the opening and measure clearance through insertion. The example shows exactly where the evidence ends. The BOM specifies a footprint. Purchasing still needs a matched connector pair and its drawing.

## Bring the work you already have

| Start with | What you can ask Codex to do |
| --- | --- |
| A brief, drawing or set of constraints | [Design a part](references/custom-part.md) or [build a new assembly](references/new-assembly.md). Keep editable parameters, printable meshes and measurements against the brief. |
| Models from different editors | [Inspect and align STEP exports](references/fit.md) from tools such as FreeCAD, Onshape, KiCad and Altium Designer. Find the closest parts, save collision geometry and compare revisions. |
| A new or existing KiCad project | [Wire and route specific connections](references/circuit-authoring.md), check the saved schematic and layout, then [export fabrication files](references/board-design.md), placements and a populated model. |
| A simulation, lab report or engineering script | [Record the inputs and results](references/tool-exchange.md#keep-an-export-or-analysis-tied-to-its-inputs). Detect changed files and identify what needs to run again. |
| Product lifecycle management (PLM) and supplier exports | [Map revisions and fitted references to orderable parts](references/procurement.md). Calculate lot quantities, account for pack sizes and prepare a local quote request. |
| A design another engineer needs to reproduce | [Build a handoff](references/assembly-designs.md) with sources, an exploded view, checks and a purchasing workbook. Rebuild in a fresh directory and compare the exported solids. |

The plugin includes Python CAD and dedicated KiCad commands. Other editors contribute files. Keep native feature history, constraints and electrical rules in the source project. Use your solver for the analysis and your PLM system for controlled changes. The [tool guide](references/tool-exchange.md) lists what to export, what Codex checks locally and where to make the next edit.

## Install

1. In Codex Desktop, choose **Add plugin marketplace** if you need the community catalog. Enter `openai/community-plugins` and Git ref `main` for the published version. To fetch only this plugin, enter `.agents/plugins` and `plugins/physical-engineering` on separate lines under **Sparse paths**.
2. Install **Physical Engineering** from that catalog. Start a new chat in a writable project folder.

For a specific revision, a local checkout or shell commands, see [CLI installation and updates](references/compatibility.md#install-from-the-command-line).

### First measurement

Try this in an empty folder. The plugin includes the enclosure and board model. Measuring them uses the [local CAD runtime](references/assembly-designs.md#prepare-the-runtime-once), tested on Apple silicon macOS with Python 3.14 and uv. Setup downloads pinned dependencies.

```text
Use $engineer-subsystem. Prepare the CAD runtime if needed. Copy the
sensor-enclosure example here and build it. Show me the exploded assembly.
Can we raise the board 0.50 mm and still leave at least 6.10 mm under
the lid? Measure both positions, keep the original and show me the gap.
```

Expect **6.20 mm** originally and **5.70 mm** after the move. Both positions clear the lid. Only the original meets the requirement.

Already have two solids? [Measure your own STEP files](references/fit.md). Native board work needs [KiCad](references/board-design.md). To try the plugin with Python alone, [check a battery estimate after changing a sampling interval](references/tool-exchange.md#keep-an-export-or-analysis-tied-to-its-inputs).

## Try it on your project

Open the project folder in Codex. Pick the skill that matches the work. Name the revision and the decision you need to make.

**Design a handheld** from a [brief](references/brief-template.md).

```text
Use $engineer-subsystem. Design a handheld around the display drawing,
button travel and board outline in this folder. Compare two mounting
options. Keep the connector accessible and show how the case goes
together. Give me editable geometry and flag dimensions you had to assume.
```

**Check a board change** against an enclosure.

```text
Use $verify-engineering-design. Compare both KiCad board revisions with
the Onshape lid export at the mounting datums. We need 0.5 mm minimum
distance from the components to the lid. Show the closest pair. Use the
fitted BOM, placements and export logs to flag missing or uncertain models.
```

**Prepare a prototype build** for review.

```text
Use $prepare-engineering-handoff. Reconcile the fitted parts with our PLM
export and supplier pack sizes for 20 units. Rebuild the assembly. Show me
which results you reproduced, which came from supplied reports and what
we need to measure on the first unit. Keep the quote request local.
```

## Worked examples

| Start here | What you can repeat |
| --- | --- |
| [Handheld display and window](references/imported-assembly.md) | Bring a supplied solid into a new assembly, check the gap and rebuild with the original inputs. |
| [Two-piece gauge](references/new-assembly.md) | Write a complete assembly from an empty directory and measure a slot between two printable parts. |
| [Indicator PCB](references/new-board/README.md) | Build a board from scratch, then [design a cover around its connector](references/indicator-enclosure.md). |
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
