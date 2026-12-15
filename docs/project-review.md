# Autonomous Logistics Robot — engineering review

**Release assessment.** The repository documents a physical prototype and includes useful code listings. A reader can inspect the design, but cannot yet reproduce the reported trials from a clean checkout. Resolve the electrical discrepancies before powered testing and reconcile the experimental record before presenting the results as verified.

## 1. Resolve before powering the drive

| Finding | Evidence | What closes the issue |
| --- | --- | --- |
| The stop command has opposite definitions | The [thesis](thesis/thesis.pdf#page=46) says a true emergency-stop message drives GPIO 5 HIGH on p. 46 and LOW on p. 91. The [drawing](../hardware/drawings/electrical-schematic.pdf) appears to route the relay signal to G23. | Compare the installed wiring, relay polarity and actual ESP32 firmware. Record the pin and states for startup, run, stop, lost control power and reset. Verify with the drive supply isolated before any motion test. |
| The switching path needs a rating check | Page 26 gives a 10 A relay rating. Page 92 describes a 25 A peak design load and a 30 A fuse. The drawing appears to place relay contacts in the power path. Page 30 describes the pushbutton in a control circuit. | Trace the as-built power path and identify what current each contact carries. Have the DC load ratings and protection reviewed against the installed components. Treat the drawing as provisional until resolved. |

## 2. Drive software and integration

The [C++ driver](../software/recovered/driver/ddsm_hardware_interface.cpp) is a recovered listing. These findings describe that file. The deployed binary could differ.

| Priority | Finding | Verification required |
| --- | --- | --- |
| High | Initialization indexes `motor_ids_[i]` for every joint without checking the list length (lines 58–66). Missing direction entries can silently become zero through map lookup. | Reject missing, duplicate or inconsistent IDs, invalid signs and malformed parameters before opening the port. Test each invalid configuration. |
| High | Failed feedback leaves old state available, motor error bytes are ignored, and failed sends still lead to an OK result (lines 132–166). Deactivation closes the port without an explicit stop in the listing. | Test lost replies, CRC faults, device errors, partial writes and deactivation using a simulated serial endpoint. Define timeout, stop and recovery behavior before hardware trials. |
| High | Deactivation closes the serial port. Activation sends mode commands without reopening it or checking success. | Exercise configure → activate → deactivate → activate and require valid feedback after reactivation. |
| Medium | Page 53 labels IDs 1 and 2 as left and assigns a 0.98 trim to the right side. The driver applies 0.98 to IDs 1 and 2 (line 150). | Publish a joint-to-ID table with direction and trim based on measurements. |
| Medium | The hardware launch declares port and baud arguments but never uses them. The camera launch lacks the original transform callback. LiDAR settings specify LD19 and a 180°–270° crop. | Verify the actual serial devices, sensor model, mounting transforms and visible scan sector. Document the camera serial numbers and check the TF tree for missing or competing publishers. |

The [source inventory](../software/README.md) identifies the ten recovered listings. To reproduce the project, restore the original package manifests, driver header and plugin registration, robot descriptions, controller and Nav2 parameters, scan merger, world, maps and ESP32 firmware. Pin the tested ROS distribution and dependency versions. Keep the guide's proposed Jazzy migration separate from the historical Gazebo Classic test environment.

## 3. Experimental claims

| Evidence | Interpretation and correction |
| --- | --- |
| Chapters 4–5 report hallway testing. The conclusion on pp. 93–94 says mapping, localization and navigation had yet to be implemented. | The [demonstration](../media/video/IMG_1501.MOV) shows mapping and hallway footage. Date the development stages and rewrite the conclusion against the final tested revision. |
| Pages 75 and 78 report two successful physical runs out of three. They mention a misplaced box or narrow passage and also a goal outside the costmap. | The README currently links the costmap error to a physical trial. Keep the two events separate until timestamps establish which failure ended which run. An 83-cell map has valid column indices 0–82. Index 84 is outside. |
| Pages 77–78 attribute results to the EKF. Pages 80–81 say it was commented out. Appendix B includes it in the launch description. | Associate each run with a launch revision, parameter dump, node list and recorded topics. Confirm which process published filtered odometry. |
| Page 77 reports forward motion as +0.775 m/s along Y with X near zero. | Check the odometry child frame, axis convention and original messages. Distinguish body-frame velocity from displacement along a map axis. |
| Page 75 infers absence of drift from stable covariance. | The square roots on p. 77 are consistent with about 2.8 cm and 15.4°. These describe estimated uncertainty. Measure drift against an independent reference over repeated runs. |

Preserve the reported counts of 3/3 simulation scenarios and 2/3 physical trials with their denominators. For each trial, record the map, start and goal, payload, obstacle layout, operator interventions, completion criterion, end state and log link. The sample is too small to establish a general reliability rate.

## 4. Calculations and economics

- **Drive geometry.** With a 0.05 m radius and 0.30 m track, 0.5 m/s gives 95.49 RPM per side. A 1 rad/s in-place turn gives opposite wheel speeds of 28.65 RPM. The example truncates both to integers. Page 53 correctly converts 330 RPM to 1.73 m/s, but p. 19 lists 200 ± 10 RPM no-load speed. Label 330 as the command limit and use measured speed for performance claims.
- **Equations.** On p. 54, show the divisors in both symbolic expressions. Use `v = R(ωR + ωL)/2` and `ω = R(ωR − ωL)/L`. Equation 3.20 repeats qx. The planar quaternion has qx = qy = 0.
- **Parts cost.** The 15 line totals on p. 83 add to **736,842 KZT**, matching the slides. Pages 86–87 use 729,325 KZT. The difference is 7,517 KZT. At 5% of the table total, annual maintenance is 36,842.10 KZT. Adding the stated electricity assumption gives 77,342.10 KZT per year.
- **Runtime.** The nominal battery energy is 14.8 V × 9 Ah = 133.2 Wh. At the assumed continuous 450 W load this yields about 17.8 minutes before losses. Reconcile the several-hour statement on p. 29 with a measured average load and charging schedule. Check whether the laptop uses a separate power source.
- **Payback.** Equation 6.4 subtracts the upfront cost from annual labor savings, then equation 6.12 uses that result as a recurring annual benefit. Use upfront cost divided by recurring net annual savings. Document labor actually displaced, supervision, charging downtime and replacement costs before quoting a payback period.

## 5. Drawings, models and media

- The [600 mm profile drawing](../hardware/drawings/aluminum-profile-600mm.pdf) calls out 20 × 40 mm. Slide 35 and Appendix S identify 20 × 60 mm. Verify the installed section before ordering material.
- The [kinematics drawing](../hardware/drawings/kinematics.pdf) includes a gas-temperature valve legend. Remove the unrelated labels in the CAD source and regenerate the PDF.
- All 19 binary STL files passed length checks. [Part 1](../hardware/3d-printing/stl/30.05.2026/1.stl) has 14 edges whose exact endpoint pairs occur other than twice. Inspect for seams, duplicate faces or coincident vertices in a mesh inspector and preview the sliced layers. All four 3MF containers passed archive integrity checks.
- The [AVI](../media/video/test8.avi) shows a CAD disassembly sequence. The [MOV](../media/video/IMG_1501.MOV) contains the project demonstration, including footage labeled 6 kg and 8 kg. The labels alone do not establish a rated payload or sustained run duration.

## Scope and limits

The review used the 139-page PDF, editable manuscript, defense slides, repository documentation, code, exported drawings, file checks and sampled video frames. The 11 DWG files were checked for format signatures only. Native CAD geometry, tolerances and physical fit remain unverified. No complete ROS workspace, recorded ROS bags or physical test rig was available for an independent run. Regulatory compliance, bibliography accuracy and battery endurance were not independently established.
