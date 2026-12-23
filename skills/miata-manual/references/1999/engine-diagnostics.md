# 1999 Miata engine codes, scan data and readiness checks

Source — 1999 Mazda MX-5 Miata Workshop Manual, form 1593-10-97K (PDF p. 1).

## Check-engine light never comes on

Row 15 in the quick diagnosis chart marks two possibilities for a dark malfunction indicator lamp (MIL). The bulb may have burned out or the instrument cluster, including its circuit board, may be damaged. (PDF p. 127, printed 01-01A-100)

The full symptom 15 chart also considers a blown fuse and an open or short to power between lamp and PCM. Start with the ROOM fuse. If intact, check the MIL PID with ignition on. If the PID says ON, the next voltage checks require more than 10.5 V at the MIL fuse and at the positive side of the bulb socket with bulb removed. (PDF p. 154, printed 01-01A-127)

## OBD II drive cycle selection

Keep the battery connected during and after the procedure to preserve memory. Use NGS tester readings for speed and rpm since the instruments can differ from the PCM. Check readiness and the RFC FLAG before selecting the mode from Mazda's flowchart. (PDF pp. 38–39, printed 01-01A-11 through 01-01A-12)

## Mode 2 for EGR readiness

Fully warm the engine and switch off electrical loads including headlights, blower and rear defroster, plus A/C. Hold a steady speed for **60 seconds**. For a manual, use **fifth gear at 52–58 km/h (32.24–35.96 mph)**. For an automatic use D at 51–57 km/h (31.62–35.34 mph). (PDF pp. 39–40, printed 01-01A-12 through 01-01A-13)

## Mode 4 cold-start requirements

Before starting Mode 4, coolant must be **0–30 °C (32–86 °F)** and intake air 10–60 °C (50–140 °F). Barometric pressure must be at least 72.0 kPa (21.3 inHg) and the fuel gauge must indicate 15–85%. Use the timing diagram for the subsequent warm-up and drive stages, which are timed from engine start. (PDF p. 41, printed 01-01A-14)

## P0130 front heated oxygen sensor switching

The qualifying interval between signal reversals is **2.67 seconds or longer for a manual** or **2.90 seconds or longer for an automatic**. Vehicle speed must exceed 5.6 km/h (3.5 mph). The engine speed window is 750–3,090 rpm for manual and 810–3,090 rpm for automatic. (PDF p. 55, printed 01-01A-28)

The monitor also limits variation over 0.51 second. On the manual, engine speed must change by less than 670 rpm, charging efficiency by less than 50% and throttle position sensor input by less than 0.31 V. On the automatic the respective limits are less than 580 rpm, 16% and 0.16 V. Record freeze-frame PIDs and monitor test results before proceeding. If diagnosis calls for fuel system work, follow section 01-14’s precautions before and after the job (PDF pp. 237–238, printed 01-14-1 to 01-14-2). (PDF p. 55, printed 01-01A-28)

## P0325 knock sensor circuit

After engine start, a knock sensor input **below 1.25 V or above 3.75 V** meets the detection criterion. Record the freeze-frame data first. Along with sensor condition and installation, check the connectors and the circuit between sensor terminal A and PCM terminal 2F. (PDF p. 78, printed 01-01A-51)

## P0335 crankshaft signal and sensor air gap

P0335 indicates loss of the crankshaft position sensor's NE signal while running. Record the freeze-frame data first. The chart checks connector condition and wiring before the sensor gap. Check sensor B to PCM 2J and sensor A to main relay D. (PDF p. 78, printed 01-01A-51)

To adjust the gap, loosen the sensor bolt and use a feeler gauge at the four projections on the plate behind the crank pulley. Set 0.5–1.5 mm (0.020–0.059 in), then tighten the sensor bolt to 7.9–10.7 N·m (69.5–95.4 in·lbf). If adjustment is impossible, Mazda directs attention to replacement of the plate or sensor. Avoid pulling hard on the harness. (PDF p. 306, printed 01-40-14)

## P0453 high EVAP pressure sensor input

The PCM sees fuel tank pressure sensor voltage above 4.8 V during the 1–3 second window after start, with coolant below 80 °C (176 °F). Save freeze-frame data, inspect sensor and PCM connections, then check the FTP V reading if connections are sound. (PDF p. 91, printed 01-01A-64)

## P0507 high idle

Actual idle is approximately 200 rpm or more above target for 14 seconds with the brake pedal depressed (brake switch on) and steering straight ahead (power steering switch off). After recording freeze-frame data, check for pending or stored P0117, P0118, P0506 and P1504. If absent, the chart considers timing or engine speed, accelerator free play, intake vacuum leaks and idle air control operation. (PDF p. 99, printed 01-01A-72)

## P1123 throttle reported stuck open

The PCM detects throttle position over 50% while engine speed exceeds 500 rpm and intake mass flow is below 5.3 g/s. After recording freeze-frame data, inspect connections to the throttle position sensor, airflow sensor and PCM. With connections sound, check whether the throttle opens and closes with pedal movement. (PDF p. 105, printed 01-01A-78)

## TP V closed and wide-open references

The scan tool's TP V signal should read 0.1–1.1 V at closed throttle and 3.0–4.6 V at wide-open throttle. The PCM terminal listed is 3E. (PDF p. 299, printed 01-40-7)

## P1504 idle air control circuit

The first step is to enter any unrecorded freeze-frame PID data on the repair order, then continue to the idle air control valve and PCM connector check. The code concerns missing valve voltage during driving, excluding cranking, with battery positive voltage above 11 V and valve actuation time of 0.37–1.43 ms. (PDF p. 119, printed 01-01A-92)

## Intake air temperature sensor resistance

Use this bench test only after detecting a problem. With the IAT sensor disconnected and removed, heat the water bath gradually and track the temperature with a thermometer. Expect 2.09–2.81 kΩ at 20 °C (68 °F) and 0.274–0.370 kΩ at 80 °C (176 °F). Replace an out-of-range sensor. If resistance is correct but scan data is wrong, check reference and ground circuits as shown. (PDF p. 301, printed 01-40-9)

## Warm idle and ignition timing in test mode

For the tune-up checks warm the engine, use neutral on a manual or P on an automatic, turn off electrical loads, verify full battery charge and wait for the electric fan to stop. Use the NGS tester at data link connector 2 to monitor RPM in test mode as shown. The idle target is 750–850 rpm. Adjustment uses the air adjusting screw (AAS). Leave the factory throttle adjusting screw (TAS) untouched. (PDF p. 215, printed 01-10-17)

With idle in range, use a timing light on the first cylinder lead. Check the white pulley mark against T on the cover. The yellow mark should indicate 9–11° before top dead center in test mode. After switching test mode off the yellow mark range is 6–18° before top dead center. Use the sensor and transmission switch checks if timing is outside specification. (PDF p. 215, printed 01-10-17)

## Idle changes when air conditioning is switched on

After the idle checks and with test mode off, the A/C and blower check in the procedure specifies **950–1,050 rpm** on a manual. For an automatic, the procedure gives 750–850 rpm in N or P and 700–800 rpm in D. Exclude the brief drop just after an electrical load comes on. If idle is abnormal under all three listed load conditions (electrical, steering and A/C), inspect the idle air control valve. For problems under only some loads, check the related switches, wiring and connectors. (PDF p. 216, printed 01-10-18)

**Manual transmission discrepancy.** The troubleshooting chart also gives 950–1,050 rpm, but the technical data list **900–1,000 rpm** for the same A/C and fan setting. Confirm the applicable service information before treating a borderline reading as evidence of a fault. (PDF pp. 177, 315 and 317, printed 01-01A-150, 01-50-1 and 01-50-3)
