# Engineering brief

Start with the decision the next engineer needs to make. Fill in the fields that affect it. Keep unknowns visible.

| Question | What to record |
| --- | --- |
| What are we deciding? | Intended use, proposed change, what must stay fixed and who needs the result. |
| Which design? | Item IDs, revision, configuration, native editor or PLM record, selected export and source date. |
| What meets what? | Datums, axes, units, installed transforms, intentional contacts, travel, service access and keepouts. |
| What counts as passing? | For each requirement, name the property, limit, tolerance, operating conditions, method and evidence file. |
| What assumptions matter? | Drawing vs measurement vs estimate, missing models, material and process, loads, environment and uncertainty. |
| What else depends on this? | Circuits, analyses, scripts, suppliers, approved alternates, build quantity and tests affected by a revision. |
| What should travel? | Editable source, exchange formats, reports, BOM and rebuild instructions. Identify private files, allowed recipients and decisions that need approval. |

For a plant monitor, require at least 0.5 mm between the installed sensor and lid at the specified stack height. Measure the populated board and lid exports in their installed pose. Report the closest pair. Ventilation, condensation and reading accuracy need separate tests.

Use the [exchange guide](tool-exchange.md) to record inputs and outputs. For [assemblies](assembly-designs.md), put measured limits in `assembly.json` and decisions in `handoff.md`. For a [single-part study](custom-part.md), put supported checks in the requirements JSON and save the human brief in `src/brief.md`. When requirements change, preserve the original result and measure the old geometry against the new limits before revising it.
