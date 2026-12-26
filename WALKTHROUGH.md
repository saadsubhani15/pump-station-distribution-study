# Walkthrough | Ten checkpoints

Use the case selector in docs/index.html and keep PS01_Study.pdf beside it. For each step, predict a result before checking it. The quantities below are calculated for this example.

## 1. Read the load schedule

Find P1 in PumpStation_LoadSchedule.xlsx. A 150 kW motor at 90% shaft loading delivers 135 kW. Divide by 0.95 efficiency to get 142.11 kW electrical. Divide again by 0.88 power factor to get 161.48 kVA. At balanced 600 V this is 155.39 A. Calculate kvar as kW times tan(acos(PF)). P3 is on standby. Sum kW and kvar separately and take their vector magnitude. Two pumps plus auxiliaries give 393.07 kVA. Three give 554.55 kVA. The growth factor scales demand as a planning sensitivity. Sustained overload of individual machines is not assumed permissible.

## 2. Decide which operating case matters

Compare Duty, Growth and 500 growth. Demand including 30% growth is 510.99 kVA before network losses. A 500 kVA main reaches 107.79% loading. The 750 kVA option reaches 70.82%. Why are 510.99 kVA and 531.17 kVA both correct? The second is measured in the model at the grid and includes network real and reactive demand.

## 3. Trace the single-line drawing

Follow GRID, T1, MAIN, F1, MCC and F4 to pump P3. Trace F7 from MAIN through T2 and F8 to PANEL. Open drawings/SLD-01.dxf in AutoCAD, zoom to extents, inspect labels, and save a working copy. Check the text and layer visibility. Practice changing the T2 label in the copy and marking the revision. This checks drafting only. The original DXF was generated with Python.

## 4. Check feeder selection

Use results/sizing.csv. F1 carries 699.2 A in Combined. Two parallel runs at the exercise limit of 300 A per set fall short. Three give 900 A. Compare F4's current margin and voltage drop separately. These assumed limits omit installation-specific derating and code requirements.

## 5. Locate the voltage drop

Choose Growth. Read MAIN, AUX, LV and PANEL in sequence. A 95% target on a 208 V bus is 197.60 V. The panel gets 196.47 V. Select Aux upgrade and it reaches 198.26 V. Each cable can pass a local drop screen while the sum of cable and transformer drops fails the end-voltage screen. Check Start P3 separately. The starting current varies with voltage because this case uses constant impedance. The case cannot tell you how long acceleration takes.

## 6. Check the cost in fault duty

Read results/faults.csv and upgrade_faults.csv. Divide 250 MVA by √3 times 25 kV to check 5.77 kA at GRID. A larger T2 at fixed percentage impedance lowers the impedance in ohms. More current can then reach a panel fault. Check 2.70 versus 3.95 kA. Motor contribution, ground faults and arc flash are outside this model.

## 7. Read the protection plot

At a shared current, subtract branch time from main time using results/timing.csv. In the shaded P3 range the smallest sampled gap is about 0.558 s. It exceeds the exercise target of 0.30 s. The curves are illustrative. Device tolerances, breaker clearing, transformer inrush, motor acceleration and damage limits still require review. A timing gap alone cannot prove full coordination.

## 8. Rebuild the materials allowance

In results/materials.csv F1 counts three parallel sets over 40 m. At CAD 155 per set-metre, that line costs CAD 18,600. Sum all rows for CAD 207,950. Rates are invented for the baseline and exclude installation, motors and contingency. Do not present these as quoted prices or savings.

## 9. Verify the result yourself

Run the README commands. Compare results/cases.csv against results/crosscheck.csv. One method solves nonlinear AC power flow. The other sums currents from the loads back to the grid, updates voltages out to the loads and repeats. Both can share wrong assumptions. Explain why a 750 kVA main passes Growth but fails Combined. Decide whether to request a pump operating sequence or price a larger main.

## 10. Present the work

Show the baseline drawing, the Growth and Aux upgrade views, and the fault-current tradeoff. Identify what you checked personally and what was generated. For a portfolio version, publish the study folder only after review. Keep private application notes separate. The first question to answer in an interview is which pumps may operate together.
