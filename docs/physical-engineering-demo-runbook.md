# Give Pip a face

[![Pip, a 65 mm quad with an amber LED face](../plugins/physical-engineering/assets/pip.png)](../plugins/physical-engineering/references/pip/README.md)

**Can the propeller take a bite out of Pip’s face?** Let people see the parked blade and make a call before you turn it.

Use the [Pip walkthrough](../plugins/physical-engineering/references/pip/README.md) for setup and exact commands. Install the revision you plan to show. Check the CAD runtime, KiCad 9.0.2 for macOS and its stock libraries before presenting. Start in a fresh folder. Keep a second, completed build handy for opening large models.

## 1. Give the quad a front

> It’s surprisingly hard to tell which way a tiny quad is pointing. Let’s give it a face. Two amber LEDs for the eyes. We get the smile for free on the silkscreen.

```text
Use $engineer-subsystem. Copy the editable Pip example from references/pip
into this folder. Run just the KiCad stage. Show me the wired schematic,
the layout before and after routing the LED connections, and the checks
on the exported board. Stop before showing the frame.
```

Open `pip/board/project/eyes.kicad_pro`. Trace one branch from the 3.3 V pad through R1 and D1 to return. R2 limits the other eye independently. Show the smile on the front silk layer. The board handles the lights. A separate controller would fly the quad.

## 2. Freeze the propeller

```text
Build the Pip model with the populated STEP from that release. Open
model/turn.html at the starting angle. Tell me the gap between the
blade tip and the board at this angle. Hold the rest.
```

> That’s 1.26 millimeters of daylight. We only asked for half a millimeter. Would you sign off on that?

This view isolates the front left propeller and board during layout. The first position predates the hood and guards.

## 3. Turn the blade

Drag the slider slowly. Pause at **23°**. The board is still clear, but the gap has fallen below the limit. At **27°** you can see the first overlap in the one-degree samples. Continue to **36°**.

```text
Show the same pair with the blade turned 18 degrees farther.
Open the shared material by itself. Which part did the tip catch?
```

Open `model/checks/turned/fit.step`, then fit `interference.step` from the same directory to the window. That little sliver is **0.342 mm³**. The tip clips the board edge. No animation or flight model is needed to find it.

![Three plan views of the measured collision and the fix](../plugins/physical-engineering/assets/pip-clearance.svg)

## 4. Keep the circuit and fix the mount

```text
Show how the revised hood holds the same PCB 10 mm farther back.
Open the full-turn check for the front left prop. Compare all four
rotors and tell me which part is now closest. Open model/viewer.html.
```

Choose **10 mm back** in the browser. Show `model/checks/face-front_left/fit.step` if someone wants the solid geometry. The cylinder reserves room for every blade angle plus 0.20 mm at the rim and each end. The LED is now **3.06 mm** away. Across the whole quad, the closest gap is **0.95 mm** at the guards. The target stays **0.50 mm** throughout.

Follow **Explore the drone in 3D**. In the viewer, choose **Eye board**, **Exploded**, then **Assembly**. Finish on the face. Open **Parts list** if someone wants to trace D1 back to KiCad.

> Same board. Same motor spacing. We moved the mount ten millimeters and caught a blade strike before printing the frame.

The design files include the KiCad project, board fabrication exports, frame and hood meshes, editable CAD and clearance measurements. A physical prototype still needs hardware selection, wiring, retention and deflection checks.

## Optional audience challenge

Give Codex a fresh dimension after the walkthrough. Try this one first so you know which second gap to look for.

```text
In a copy of the CAD source, bring the board 1 mm forward from the
revised position. Reuse the KiCad export. Rebuild in model-forward.
How much room is left between the board and the propeller sweep?
What about the board and the frame? Keep the 0.50 mm limit.
```

The blade still has **2.64 mm** to spare. The board now sits just **0.596 mm** from the frame. Ask which dimension the audience would measure on the first print.

## Extend the demo later

Keep Pip as a common example as more tools become available. Start with supplier drawings and motor test data. Track the exact board, frame and cell revisions in PLM. Use a custom calculation to estimate hover current, then compare a simulation with bench measurements. Today’s walkthrough ends at the CAD and PCB checks.

For a CAD-only session, use the [plant monitor enclosure](physical-engineering-enclosure-runbook.md). For work in other editors, see the [tool guide](../plugins/physical-engineering/references/tool-exchange.md).
