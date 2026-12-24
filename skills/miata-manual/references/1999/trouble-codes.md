# 1999 Miata diagnostic trouble codes by system

Source — Mazda 1999 MX-5 Miata Workshop Manual, 1593-10-97K. Use the exact code, transmission type and emissions specification. These entries identify what the controller detected. A code alone cannot identify a failed part. Record available freeze-frame data before clearing codes. For example, the first step on the P1345 chart calls for saving it on the repair order (PDF p. 112, printed 01-01A-85).

## Misfire, crank and cam signals

- P0300 covers random misfire. P0301, P0302, P0303 and P0304 identify cylinders 1, 2, 3 and 4 respectively. All five entries allow a flashing or steady malfunction indicator lamp (PDF p. 42, printed 01-01A-15).
- P0325 concerns the knock sensor circuit. P0335 points to the crankshaft position circuit and P0339 specifically flags an intermittent signal there (PDF p. 42).
- P1345 means the controller is missing the camshaft position signal while the engine turns. Mazda calls this signal SGC. The checks include power and signal wiring as well as the sensor (PDF p. 112).

## Airflow, throttle, pressure and temperatures

For these paired codes, the first denotes a low circuit input and the second a high input. The direction describes the electrical input. Avoid inferring actual engine temperature from the code alone (PDF p. 42).

- **P0102 / P0103** — mass airflow.
- **P0107 / P0108** — barometric pressure. P0106 concerns circuit performance.
- **P0112 / P0113** — intake air temperature. P0111 concerns circuit performance.
- **P0117 / P0118** — engine coolant temperature.
- **P0122 / P0123** — throttle position.

P1102 and P1103 involve disagreement between readings. P1102 means airflow looks low for the throttle position. P1103 means it looks high for the engine speed. P1122 points to a throttle reading stuck closed, P1123 to one stuck open (PDF p. 43, printed 01-01A-16).

## Mixture, oxygen sensors and catalyst

- P0125 flags a delay reaching closed-loop fuel control. P0171 indicates lean fuel trim and P0172 rich fuel trim (PDF p. 42).
- A front heated oxygen sensor circuit fault is P0130. Lack of activity is P0134 at the front or P0140 at the rear. P0138 indicates high input at the rear (PDF p. 42).
- Heater circuit codes distinguish front low/high (P1135/P1136) and rear low/high (P1141/P1142). The P1170 check looks for a front sensor signal above 0.45 V for 42 seconds while the warmed engine runs at 1,500 rpm or more (PDF pp. 43–44 and 109, printed 01-01A-16–17 and 01-01A-82).
- Check which emissions regulations the car meets before interpreting warm-up catalyst efficiency codes. The table assigns P0421 to California-specification cars and P0420 to the others (PDF p. 42 and footnotes on PDF p. 44).

## EVAP pressure, venting and fuel level

- P0452 and P0453 flag low and high evaporative system pressure sensor inputs, respectively. P0455 flags a leak. P1450 identifies an EVAP system malfunction. P0443 concerns the purge valve circuit, P0446 the vent control and P1449 an open or short in the canister drain cut valve circuit (PDF pp. 42–44, 112).
- **Check the printed code carefully.** The summary on PDF p. 42 prints P0422 for an evaporative leak check. The detailed leak-check chart on PDF p. 85 (printed 01-01A-58) is labeled P0442. Confirm the code on the reader and applicable service information before selecting a test. Do not assume the codes are interchangeable.
- P0461 concerns fuel level sensor range or performance. **The book reverses the other two labels.** PDF p. 43 lists P0462 as low and P0463 as high, but the charts and detection criteria on pp. 96–97 (printed 01-01A-69 and 01-01A-70) give the opposite order. Confirm the observed code and applicable service information before using either chart.

## Idle, power steering and EGR

- P0506 means idle is below target and P0507 above it. P1504 concerns the idle air control circuit. P1523 points to the VICS circuit. P0550 points to the power steering pressure switch circuit (PDF pp. 43–44).
- P0401 means too little EGR flow, P0402 too much. For an electrical open or short, P1487 directs attention to the EGR boost sensor solenoid, while P1496, P1497, P1498 and P1499 distinguish EGR motor coils 1 through 4 in order (PDF pp. 42 and 44).

## Speed signals, pedal switches and transmission

P0500 concerns vehicle speed. P0703 points to the brake switch input and P0704 to the clutch switch input. For P0705, identify the gearbox first. Mazda lists a neutral switch circuit fault on a manual and a range switch circuit fault on an automatic. P0706 denotes an open range switch circuit (PDF p. 43).

- On the automatic, distinguish turbine/input speed (P0715), transmission output speed (P0720) and engine speed sent from the powertrain control module to the transmission controller (P0725). P1601 concerns communication between those controllers (PDF pp. 43–44 and 431–432).
- P0741 indicates that the converter clutch fails to engage when commanded. P0742 indicates engagement without the command. Check the chart's fluid, hydraulic and control possibilities before attributing the fault to the solenoid. Its electrical open and short have separate codes P1740 and P1742 (PDF pp. 43–44 and 433, printed 05-01-9 for the diagnostic chart).
- The automatic transmission listings distinguish a throttle position sensor open (P1771) from a short (P1772) on PDF p. 44.
- For shift solenoid A, P0751 means stuck off and P0752 stuck on. P1751 means an open circuit and P1752 a short. For B the corresponding pairs are P0756/P0757 and P1756/P1757 (PDF p. 43).

## Charging and control module codes

P1562 concerns low +BB voltage at the PCM. P1608 points to an internal PCM circuit fault and P1609 specifies the internal knock sensor circuit (PDF p. 44, printed 01-01A-17).

For P1631 the PCM sees generator output below 8.5 V while requesting more than 20 A. P1632 concerns battery voltage monitoring, P1633 overcharge and P1634 an open generator B terminal circuit. The four P163x entries show the malfunction indicator lamp off. The lamp alone won't rule them out (PDF pp. 44 and 121, printed 01-01A-17 and 01-01A-94).
