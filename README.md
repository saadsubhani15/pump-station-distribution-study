# PS-01 | Pump station distribution and protection study

Can a 25 kV supply serve a third 150 kW pump and future demand? This fictional station steps down to 600 V for the motors and 208 V for two panel loads. A seven-load schedule feeds a balanced, 11-bus model with eight cable routes.

**[Read the five-page report](PS01_Study.pdf)** · [View the one-line](drawings/SLD-01.svg) · [Follow the calculations](WALKTHROUGH.md) · [Compare scenarios](results/cases.csv)

![Baseline single-line diagram](drawings/SLD-01.svg)

## What changed the decision

Two pumps with 30% demand growth load the 750 kVA main transformer to 70.82%. Even so, the remote panel reaches just 94.46% of nominal, below the study's 95% target. Increasing the auxiliary transformer from 45 to 75 kVA raises that to 95.32% and increases the estimated maximum three-phase panel fault current from 2.70 to 3.95 kA.

Allowing all three pumps to stay on with the same growth changes the problem. Main transformer loading reaches 101.29% on the baseline. A 1,000 / 75 kVA alternative clears the voltage screen by only 0.15 percentage points. The next design input is whether that operating mode must be supported. The starting case needs a separate dynamic assessment.

## Reproduce on Windows

Extract the entire project. Open docs/index.html locally to switch between nine precomputed cases. No server or Python installation is needed for viewing. The PDF is a fixed print of the reference study.

From this folder in PowerShell with Python 3.13 installed, run the following.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe study.py
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe drawing.py
.\.venv\Scripts\python.exe report.py
Start-Process .\docs\index.html
```

The reference run passes 42 model checks. A separate radial sweep checks all 99 bus voltages and nine source real powers against the AC solution. See results/crosscheck.csv. Both models use the same hypothetical inputs. Agreement tests implementation only.

## File map and limitations

* PumpStation_LoadSchedule.xlsx is a standalone calculation workbook. Python holds its own inputs and compares two demands with fixed reference values. Editing the workbook does not change the model.
* study.py runs the balanced AC load flows, three-phase fault estimates and illustrative relay curves. The results folder includes the CSV tables and study.json.
* verify.py independently implements the reference network. When revising the network, update the second implementation separately.
* drawing.py exports static CAD geometry and SVG from a separate layout. The DXF is editable and has no intelligent AutoCAD Electrical object data.
* report.py regenerates docs/index.html. The narrative in template.html and the drawing labels describe the reference cases. Review both after changing inputs. Print the refreshed page to PDF to update the static copy.

Educational concept developed with AI assistance. All ratings, source strengths, conductor limits, relay parameters and costs are assumptions. No field tests, utility data, vendor curves, final equipment selections, code review or construction approval. The report links technical references and explains exclusions.
Optional MATLAB exercise: run check_loads from this directory to recompute demand from results/loads.csv. The reference checks ran in Python. The MATLAB script is untested.
