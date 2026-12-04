# Give Pip a face

Once a tiny quadcopter gets across the room, it’s hard to tell which way it’s pointing.

Give it two amber eyes. Put them on a small circuit board and tuck it between the front propellers. Now turn a blade.

[![Pip, a mint quad with an orange hood, two amber LED eyes and a silkscreen smile](../../assets/pip.png)](airframe.py)

The frame measures **65 mm diagonally between motor centers**. The picture is a render of the CAD assembly with the LEDs lit for illustration. The eye board is the circuit you design here. The separate flight controller, battery and motors are space models.

## Try it in Codex

[Install Physical Engineering](../../README.md#install) and open a writable folder. This example uses the plugin’s CAD runtime and the macOS KiCad 9.0.2 bundle. If you only want to inspect the design, the pictures and measurements below follow the same build.

```text
Use $engineer-subsystem and the Pip example in references/pip. Copy
the editable design here. Build the two LED eyes in KiCad and show me
the traces. Put the exported board between the front props. Show me
the front left blade parked, then turn it another 18 degrees.

Keep the PCB and motor spacing fixed. Show how moving the board back
changes the clearance. Check a full turn at every motor, keep the
collision geometry and open model/turn.html so I can turn the blade. Then
show me the exploded view.
```

## Start with the eyes

[![KiCad layout with the two LED footprints, power pads, resistor pads and the smile printed between the eyes](../../assets/pip-board.png)](eyes.py)

The [board source](eyes.py) creates a **20 × 10 mm** two-layer PCB. Follow the coral trace from J1 pin 1 to the two 680 Ω resistors. Each resistor feeds one LED. The blue traces return to J1 pin 2 on the back. The smile is on the front silkscreen.

Assume a regulated 3.3 V supply and a 2.0 V forward drop. Each branch draws about **1.9 mA**, or **3.8 mA** together. Check the selected LED and rail before wiring. J1 is a pair of plated holes for leads, so the fitted parts list contains only D1, D2, R1 and R2.

## Watch the front left blade

![With the board in the first position, the parked blade clears by 1.26 mm and the turned blade clips it. Moving the same board back 10 mm leaves 3.06 mm to the nearest LED across a full turn.](../../assets/pip-clearance.svg)

1. **Parked.** Try the board near the nose, before designing its mount. At 18° the front left blade clears the board by **1.26 mm**.
2. **Turned.** At 36° the tip cuts into the board. Open the two solids together, then open just the **0.342 mm³** they share. Checking one parked position missed the collision.
3. **Recessed.** Move the same board **10 mm** toward the center and build the orange hood around it. Now the LEDs sit closest to the front propeller sweeps. They clear by **3.06 mm**. The guards set the tightest rotor gap anywhere on the frame at **0.95 mm**.

The drawing looks down at one corner. Left and right are as you face Pip. The last panel shades the space reserved for a full turn. All reported distances come from the 3D solids.

## Prepare the tools

Use the [installed plugin root](../compatibility.md#install-from-the-command-line) for `PE_PLUGIN` and [prepare the CAD runtime](../assembly-designs.md#prepare-the-runtime-once) for `PE_RUNTIME`. This recipe uses the stock libraries and matching `pcbnew` Python in **KiCad 9.0.2 for macOS**. Adjust the application path if needed. The example creates its own KiCad settings in the project.

```sh
app=/Applications/KiCad/KiCad.app/Contents
export PE_KICAD_CLI="$app/MacOS/kicad-cli"
export PE_KICAD_PYTHON="$app/Frameworks/Python.framework/Versions/Current/bin/python3"
```

## Build Pip

Run these blocks in order in the same shell, outside the plugin. Use a new folder for each revision. Stop if a command fails.

```sh
mkdir pip && cd pip
cp "$PE_PLUGIN"/references/pip/*.py .
"$PE_RUNTIME/bin/python" -B eyes.py board
```

Open `board/project/eyes.kicad_pro` in KiCad. Compare the unwired symbols in `board/symbols` with the wired sheet under `board/wired/project`. On the PCB, the supply and return are in place in `board/rails`. The [circuit tools](../circuit-authoring.md) route the two remaining connections along the specified paths. Inspect `board/left` and `board/right` to see the open count go from two to one to zero.

Check `board/release/manifest.json` for electrical, layout and schematic parity results. The release includes the populated STEP, BOM, placements, Gerbers and drills. The [airframe](airframe.py) uses the exported board. The build checks the STEP and BOM against that export. If you edit the KiCad project, [export it again](../board-design.md) before measuring the change.

```sh
"$PE_RUNTIME/bin/python" -B build.py board/release model
```

Open **`model/turn.html`** in a browser. Drag the slider from 18° to 36° or press **Turn the blade**. The build [measures the solids](motion.py) at each whole degree shown. At 23° the gap is already below the limit. At 27° the tip first overlaps the board among those samples. Choose **10 mm back** to compare against the continuous rotation envelope.

Follow **Explore the drone in 3D** to `model/viewer.html`. Choose **Eye board** to isolate the PCB, then **Exploded** to see how it seats inside the hood. The [build script](build.py) also writes the following files.

| In `model/` | What to inspect |
| --- | --- |
| `checks/parked/fit.step` and `checks/turned/fit.step` | The same board and blade at two angles. Hide the board to see the tip. |
| `checks/turned/interference.step` | Just the material shared by the blade and board at 36°. |
| `checks/face-front_left/fit.step` | The relocated board and the full rotation envelope. |
| `clearance.json`, `poses.json`, `checks/*/fit.json` | Both layouts, installed coordinates, input hashes, closest points and measured overlaps. Expect failures for the first layout. Check the final result separately. |
| `assembly.step`, `assembly.glb`, `frame.stl`, `hood.stl` | Assembled solids, colored preview and the two printable meshes. |
| `bom.xlsx` and `bom.csv` | Modeled parts and the fitted references from KiCad. Hardware selection is open. |

## What the measurements mean

The [fit check](../fit.md#check-motion) encloses the modeled propeller in a cylinder of radius **15.50 mm** over its full height. Allow **0.20 mm** extra at the rim and at each end for play. Require **0.50 mm** clearance beyond that volume. These are design assumptions. A sweep overlap tells you where to look. The separate 36° check confirms contact with an actual modeled blade.

The first two views isolate the blade and board. The finished guards would also intersect the original board position. The final board clears the frame by **1.01 mm**. The build checks all four sweeps against the board, hood, frame and flight stack. It also checks the installed solids for overlapping material at rest. Intentional mounting contacts can touch.

The board enters the hood from the rear and seats against a lip. Allow for bonding at its sides and at the two locating pins. KiCad exports a 1.51 mm substrate for the nominal 1.6 mm board. Check the actual thickness, LED seating height, leads, solder, attachment, print tolerances and blade flex on a prototype. The CAD omits wiring, adhesive and fasteners. Flight performance is untested.

## Try a change

In a copy of the design, change `FINAL_Y` in `airframe.py` from −7 to −8 mm to bring the eyes forward. From the directory containing the scripts, run `"$PE_RUNTIME/bin/python" -B build.py board/release model-forward`. Keep the original limits.

The LED still clears the front sweep by **2.64 mm**. Look at `checks/face-frame/fit.json` next. The gap between the board and the frame drops from **1.008 mm to 0.596 mm**. That leaves less than a tenth of a millimeter above the requirement. Which position would you prototype?

For your own product, use the same approach with a fan blade, hinge or sliding latch. Bring the populated model across from your board editor, try the motion that matters and repeat the check after the edit. See [working across tools](../tool-exchange.md).

## Where Pip could go next

This exercise covers CAD and PCB design. A future version could use supplier drawings to replace the motor and cell envelopes, track the matching board and frame revisions in PLM, and use a thrust stand dataset in a custom analysis script. Those measurements would make a useful starting point for a hover simulation and a bench comparison.
