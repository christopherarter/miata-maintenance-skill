# 1999 Miata diagnostic chart finder

For the 739-page workshop file, form 1593-10-97K. Use the VIN on PDF p. 2 and match the transmission and emissions configuration. Each number below is the first file page of a diagnostic chart. Several charts start halfway down a page or continue onto the next. Search the code in the [trouble code guide](trouble-codes.md) for context.

A stored code records a condition. It cannot identify the failed component by itself. Save the exact codes and available freeze-frame data before clearing anything. Follow the applicable chart's checks, warnings, branches and verification steps through to the end. For scan-tool background see PDF pp. 28–41.

## When the codes or descriptions disagree

**P0422 and P0442.** The EVAP leak entry on PDF p. 42 reads P0422. The test on p. 85 and the list on p. 426 read P0442. Treat P0422 as an unresolved index discrepancy in this edition. Confirm the actual code and applicable service information before choosing a procedure.

**P0462 and P0463.** The fuel level entries on PDF p. 43 read low then high. The charts on pp. 96–97 label them high then low, respectively. Even the detection criteria follow the opposite order from p. 43. Keep the code and observed data together. Do not choose an electrical test from either label alone. Confirm the applicable correction before proceeding.

**Cross-references without a chart.** PDF p. 83, step 2 mentions P0100 and P0120. Page 70 also mentions P0120. On p. 109, step 2 lists P0500 on the inspection side and P0504 on the action side. This copy has no corresponding standalone chart for P0100, P0120 or P0504. Verify the code and the applicable publication before following these references.

**P0705.** The manual gearbox uses the neutral input on PDF p. 101. The automatic uses range information on p. 429. Check the two separate entries on p. 43 before choosing.

## Air, temperature, throttle and idle

A low or high circuit reading can have a different cause from a performance or plausibility fault. Check the code family against PDF pp. 42–44.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0102 P0103 | 45 | Airflow signal, low or high |
| P1102 | 102 | Airflow lower than the throttle position suggests |
| P1103 | 103 | Airflow higher than the engine speed suggests |
| P0106 | 46 | Barometric reading, performance |
| P0107 | 47 | Barometric input low |
| P0108 | 48 | Barometric input high |
| P0111 P0112 | 49 | Intake temperature, performance or low input |
| P0113 | 50 | Intake temperature input high |
| P0117 | 51 | Coolant temperature input low |
| P0118 | 52 | Coolant temperature input high |
| P0122 | 52 | Throttle position input low |
| P0123 | 53 | Throttle position input high |
| P1122 | 104 | Throttle reading stays closed |
| P1123 | 105 | Throttle reading stays open |
| P0506 | 98 | Idle below target |
| P0507 | 99 | Idle above target |
| P1504 | 119 | Idle air control circuit |
| P1523 | 119 | Variable inertia charging system circuit |

## Fuel control, oxygen sensing and exhaust

Check which oxygen sensor and which circuit are involved. For the catalyst variants, use the emissions footnotes on PDF p. 44 with the entries on p. 42.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0125 | 54 | Delay reaching closed-loop control |
| P0171 | 65 | Lean fuel trim |
| P0172 | 68 | Rich fuel trim |
| P0130 | 55 | Front oxygen sensor circuit |
| P0134 | 58 | No activity from the front oxygen sensor |
| P1170 | 109 | Front oxygen sensor switching |
| P0138 | 61 | Rear oxygen signal high |
| P0140 | 62 | No activity from the rear oxygen sensor |
| P1135 P1136 | 106 | Front oxygen sensor heater, low or high |
| P1141 | 107 | Rear oxygen sensor heater low |
| P1142 | 108 | Rear oxygen sensor heater high |
| P0420 | 83 | Warm-up catalyst efficiency below threshold on non-California emissions models |
| P0421 | 84 | Warm-up catalyst efficiency below threshold on California emissions models |

## Misfire and engine position

Separate a random misfire from a cylinder-specific report, then check for related crank and cam signals. The lists are on PDF pp. 42 and 44.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0300 | 70 | Random misfire |
| P0301 P0302 P0303 P0304 | 74 | Cylinder 1, 2, 3 or 4 misfire, respectively |
| P0335 | 78 | Crankshaft position circuit |
| P0339 | 79 | Intermittent crankshaft position signal |
| P1345 | 112 | Missing camshaft signal, also called SGC |
| P0325 | 78 | Knock sensor circuit |

## Tank, vapor recovery and fuel level

Use the discrepancies above with PDF pp. 42–44 and 426–427. The first page of a chart can also contain the last steps for a different fault.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0461 | 95 | Fuel level range or performance |
| P0462 | 96 | Fuel level signal. Resolve the conflicting labels first |
| P0463 | 97 | Fuel level signal. Resolve the conflicting labels first |
| P0442 | 85 | EVAP leak check. See the P0422 discrepancy |
| P0455 | 92 | Detected EVAP leak |
| P1450 | 113 | EVAP system operation |
| P0452 | 90 | EVAP pressure input low |
| P0453 | 91 | EVAP pressure input high |
| P0443 | 87 | Purge valve circuit |
| P0446 | 88 | Vent control |
| P1449 | 112 | Canister drain cut valve circuit |

## Exhaust gas recirculation

Distinguish flow, a solenoid circuit and individual motor coils using PDF pp. 42 and 44.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0401 | 80 | EGR flow too low |
| P0402 | 82 | EGR flow too high |
| P1487 | 115 | EGR boost sensor solenoid circuit |
| P1496 P1497 | 116 | EGR motor coils 1 and 2, respectively |
| P1498 | 117 | EGR motor coil 3 |
| P1499 | 118 | EGR motor coil 4 |

## Speed, switches and transmission controls

Identify the gearbox before using these charts. Compare PDF p. 43 with pp. 426–428. For an automatic, the turbine, output shaft and engine are three different speed inputs.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0500 | 97 | Vehicle speed |
| P0550 | 100 | Power steering pressure switch |
| P0703 | 100 | Brake switch input |
| P0704 | 101 | Clutch switch input |
| P0705 | 101 | Manual transmission neutral switch |
| P0705 P0706 | 429 | Automatic transmission range switch. P0706 identifies an open circuit |
| P0715 | 430 | Automatic transmission input or turbine speed |
| P0720 | 431 | Automatic transmission output speed |
| P0725 | 432 | Engine speed input to the transmission controller |
| P1771 P1772 | 439 | Throttle position input to automatic transmission control, open or short |
| P1601 | 120 | Automatic only. Link between engine and transmission controllers |

## Automatic transmission engagement and electrical faults

Start with the correct pair for the complaint. A stuck state and an electrical failure have separate tests. The automatic transmission index is on PDF pp. 426–428.

| Code | File page | Where to start |
| --- | ---: | --- |
| P0741 P0742 | 433 | Converter clutch solenoid stuck off or on |
| P1740 P1742 | 436 | Converter clutch solenoid circuit, open or short |
| P0751 P0752 | 434 | Shift solenoid A stuck off or on |
| P1751 P1752 | 437 | Shift solenoid A circuit, open or short |
| P0756 P0757 | 435 | Shift solenoid B stuck off or on |
| P1756 P1757 | 438 | Shift solenoid B circuit, open or short |

## Power, charging and module faults

Check PDF p. 44 for the indicator and memory columns. The generator codes here can occur without the malfunction indicator lamp being on.

| Code | File page | Where to start |
| --- | ---: | --- |
| P1562 | 120 | Low +BB supply at the engine controller |
| P1608 P1609 | 121 | Internal controller and internal knock sensor circuit faults, respectively |
| P1631 | 121 | Generator output voltage signal |
| P1632 | 122 | Battery voltage monitoring circuit |
| P1633 | 122 | Battery overcharge |
| P1634 | 123 | Open circuit at generator terminal B |
