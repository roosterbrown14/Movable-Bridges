# Testing guide

**No bridge in this repository has been built or tested yet.** Every number in the READMEs is a prediction. This
guide explains how to test a built bridge so the predictions can be checked, and how to record the results so they
can be compared with `data/load_deflection.csv` and `data/failure_modes.csv`.

## 1. Test rig

* Two abutment blocks (books, wood blocks or boxes) with flat tops, a **250 mm clear gap** between their faces,
  and the tops at the same height. The CAD models put the abutment tops at z = -60 mm and the water surface (the
  table) at -150 mm, but only the 250 mm gap and level tops matter.
* Fix the printed pedestals / towers / rails with double-sided tape or hot glue at the positions on the general
  arrangement drawing.
* **Loading block:** a rigid 80 x 57 mm block (a piece of 18 mm plywood or a stack of glued sticks) centred on the
  deck at midspan. Every prediction assumes this block.
* **Load:** hang a bucket from a loop of string round the loading block, or stack weights on it. Add sand or water
  in measured steps (a kitchen scale is fine).
* **Deflection:** a ruler clamped vertically next to midspan (read to 0.5 mm), or a cheap dial gauge.

## 2. Mechanism tests (do these first, with no load)

| Test | Procedure | Record | Compare with |
|---|---|---|---|
| Opening force | Hook a luggage scale or spring balance on the crank handle at 30 mm radius and open slowly | Peak force (N) | `charts/opening_torque.png` (peak torque / 30 mm) |
| Full travel | Open and close 10 times | Any binding, skipping, string slip | - |
| Boat clearance | Hold a 90 x 180 mm card box in the channel with the bridge open | Pass / fail, smallest gap | README "boat clearance" |
| Locks | Close and lock; push the deck gently up and sideways | Does the lock hold? | - |
| Ratchet hold | Open half-way and let go of the crank | Does the pawl hold? | - |

## 3. Load test (closed and locked)

1. Place the loading block and zero the deflection reading.
2. Add load in **0.5 kg steps** up to the **working load** in the design's README. Wait 30 s at each step, then
   read the deflection.
3. Unload to zero and read the residual deflection. More than 1 mm means a joint is creeping or slipping.
4. **Proof test (optional):** reload to 1.5 x the working load.
5. **Destructive test (optional, behind a clear shield):** continue in 0.5 kg steps to failure. Note the load, where
   it broke first and how (glue joint peeled, stick snapped, pin sheared, buckled). Photograph the failure.

Never stand over or put hands under a bridge carrying more than the working load. Sand buckets fall hard.

## 4. Recording sheet

Copy `docs/test_record_template.csv` for each test. The columns match the prediction files so you can plot both
on the same chart:

```
design,date,builder,test,load_kg,deflection_mm,notes
D01,2027-01-10,initials,load,0.0,0.0,
D01,2027-01-10,initials,load,0.5,0.6,
...
D01,2027-01-10,initials,failure,38.5,,"web 5 glue joint peeled, -y girder"
```

## 5. Comparing with the predictions

* The predicted curve is linear up to the first failure. A real bridge softens slightly as hot-glue joints creep,
  so expect the measured deflection to be up to about 30 % larger than the "stiff" edge of the band.
* Failure loads within about +-40 % of prediction are consistent with the material uncertainty (see the
  sensitivity chart in the engineering report). If the failure *location* differs from the predicted governing
  mode, that is the most valuable result: record it.
* After testing, add your measurements to the design folder (`data/measured_*.csv`) and update the README tables,
  clearly labelled as **measured**.
