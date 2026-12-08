# Lantern 65 Studio

[![The released Studio aircraft with a shared camera deck and a 46-placement controller](../../../../plugins/physical-engineering/assets/lantern-65-studio.jpg)](../../../../plugins/physical-engineering/references/lantern-65-studio/README.md)

**Give the PCB designer more routing room without moving the four screws.** Can the larger board still fit? Take the December 7 Studio aircraft from three board outlines to a flight comparison. The same design question crosses CAD, KiCad and two simulators.

[Measure the STEP files](fit/README.md) · [Follow the controller](../../../../plugins/physical-engineering/references/lantern-65-studio/README.md#2-trace-a-signal-to-a-physical-location) · [Download the motion data](../../../../plugins/physical-engineering/references/lantern-65-studio/motion.csv)

## Run it in Codex

[Install Physical Engineering](../../../../plugins/physical-engineering/README.md#install). Open this folder in Codex, or download [the archive](fit/outlines.zip) and [the runner](fit/run.py) into the same folder. Prepare the [CAD runtime](../../../../plugins/physical-engineering/references/assembly-designs.md#prepare-the-runtime-once) for the solid checks. With just the installed plugin, start at the [motion exercise](../../../../plugins/physical-engineering/references/lantern-65-studio/README.md#3-compare-two-simulations).

```text
Use $verify-engineering-design. Measure all three Studio board outlines
against the same frame with the supplied fit runner. Keep every hole
fixed. Show the interference solids and the closest points. Which
options meet 0.50 mm? What changes at 0.60 mm?
```

Open `square/interference.step` in the new results folder. Look for eight separate regions of overlap where the square board meets the ribs. The rounded outline clears the ribs by 0.558 mm. Only the trimmed flight controller survives the tighter requirement. The released board has 1.600 mm to the frame, but the deck sits closer at 1.500 mm. The exercise measures the bare outlines. The deck result comes from the separate populated assembly check.

## Hand the result to electrical

Ask for the released four-layer Rev A board with 46 top placements. Use the underside center at the origin. The 26 placements seen during layout are an intermediate state. The final camera deck shares the board fasteners. Neither optional guide belongs on the released deck.

```text
Use $prepare-engineering-handoff. Record which board outline passed
and which placements still need review. Trace U2 from the controller
into a five-board parts list. Follow M4 to the installed corner. What
would you check before reusing the previous motion results?
```

Use the [placement extract](../../../../plugins/physical-engineering/references/lantern-65-studio/placements.csv) to find the gyro and count the 17 distinct order codes. The [channel table](../../../../plugins/physical-engineering/references/lantern-65-studio/README.md#2-trace-a-signal-to-a-physical-location) gives the expected stations. The fault test exchanged two motor assignments in a copy of each model. Both engines flagged M2 and M4. Keep the failed evidence with the corrected mapping.

## Change the recovery requirement

| MuJoCo 3.8 at 4.320 s | Isaac Sim 6.2 at 4.320 s |
| --- | --- |
| [![MuJoCo view of the Studio aircraft with its orange canopy and populated controller](mujoco.png)](mujoco.png) | [![Isaac Sim RTX view of the same Studio assembly](isaac-sim.png)](isaac-sim.png) |

Both cameras move with the aircraft. MuJoCo rendered a saved pose from its own flight. Isaac Sim rendered its live state at the same elapsed time. Use these views to inspect the assembly and the [motion samples](../../../../plugins/physical-engineering/references/lantern-65-studio/motion.csv) to measure recovery.

```text
Use the installed Lantern 65 Studio motion.csv. Check every millisecond
from 4 through 8 seconds. Plot both errors, mark the end of the pulse at
4.100 s and find when distance, speed and attitude all stay in bounds.
The team now wants recovery in 0.90 seconds. Is a fresh flight needed?
```

Both engines miss the new deadline by 26 ms. At 5.025 s both are within 5 mm of the target, but both are still moving faster than 20 mm/s. One sample later they meet all three conditions and stay there. This is why stopping at the first position crossing gives the wrong answer.

The supplied measurements support a new decision on an existing trajectory. A new mass distribution or actuator map needs a [new simulation](../../../../plugins/physical-engineering/references/simulation.md). Keep the controller and solver adapters in the project. The native trials used MuJoCo 3.8 and Isaac Sim 6.2 with independent state feedback. Model agreement does not clear hardware for flight.

## Which files go together?

This exercise includes the released frame, three laminate options and scalar motion measurements. The complete Studio production project, supplier session and solver installations are separate. The [November workshop](../lantern-65/README.md) remains available with its film, source kit and interactive tour. It uses a different controller and origin. Keep its board, CAD and results together.
