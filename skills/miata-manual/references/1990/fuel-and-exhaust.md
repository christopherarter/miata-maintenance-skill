# 1990 Miata rough idle, fuel diagnostics and exhaust

Source — 1990 Mazda MX-5 Workshop Manual, 1193-10-89C. Mazda lists starting VINs `JM1 NA351 * L0 100001` and `JM1 NA352 * L0 100001` (PDF pp. 1–2).

## Persistent rough idle

If the engine vibrates excessively at idle in all conditions, the first check in chart 8 is intake manifold vacuum. Mazda expects **more than 450 mmHg (17.7 inHg)** at idle. A reading at or below this threshold calls for an intake air leak inspection. If vacuum passes, check the air cleaner element before continuing to self-diagnosis. (PDF p. 174, printed F-30)

The leak inspection drawing traces the intake path through the resonance chambers, air cleaner, airflow meter, throttle body, dynamic chamber and intake manifold. Use it to locate possible leaks and repair or replace the affected parts. (PDF p. 237, printed F-93)

## Checking an injector that seems silent

Listen for each injector with a sound scope or a screwdriver while the warmed engine idles. For a silent injector, disconnect its harness and measure the injector with an ohmmeter. The component specification is 12–16 Ω. If it passes, inspect the wiring and the voltages at ECU terminals 2A, 2U and 2V. (PDF p. 256, printed F-112)

The rough-idle chart also checks for about 12 V on the W/R injector wire and uses about 14 Ω as the resistance reference. Its later checks include spark plugs, compression, timing, idle speed and fuel pressure. Use the chart's branches to decide which test follows. (PDF p. 175, printed F-31)

## Recognizing the self-diagnosis checker's startup signal

Connect the checker and selector, including the ground connection shown on F-78, with the select switch at A and the selector at 1 and SELF TEST. At ignition ON, expect a flashing **88** with a **three-second buzzer**. If 88 never flashes, check the main relay, power supply and connector wiring. If it flashes and the buzzer continues beyond 20 seconds, investigate a short between ECU terminal 1F and the diagnostic connector. (PDF p. 222, printed F-78)

Count 1.2-second pulses as tens and 0.4-second pulses as ones. A 1.6-second pause separates the two digits and a 4.0-second pause separates cycles. For multiple faults, the lowest numbered code appears first. For example, 08 points to the airflow meter circuit, 09 to the water thermosensor circuit and 10 to the intake air thermosensor circuit. Each can indicate an open or a short. (PDF pp. 223–224, printed F-79–F-80)

## Fuel pressure test conditions

The lines can stay pressurized with the engine off. Keep flames, cigarettes and sparks away. Release pressure per F-101 before opening any line. Obtain the radio code and disable audio theft protection, then disconnect the negative battery cable before fitting the gauge. Shield the connections with a rag, plug disconnected hoses and clamp the gauge between the pipe and the main fuel hose at both connections. Reconnect the battery before testing. Follow F-101 for priming and leak checks. (PDF pp. 245, 247 and 256, printed F-101, F-103 and F-112)

The F-103 gauge test specifies 265–314 kPa (38–46 psi) with F/P and GND bridged and the ignition on. Low pressure calls for a pump maximum pressure check. If pump output passes, consider a restricted line or filter. High pressure points to the regulator. Follow the complete test setup and precautions on F-101 and F-103. (PDF pp. 245 and 247, printed F-101 and F-103)

The rough-idle chart on F-31 checks pressure at idle with the regulator vacuum hose disconnected. Both pages give 265–314 kPa, but the printed psi ranges disagree. Keep the test conditions separate and use the original metric values. (PDF pp. 175 and 247, printed F-31 and F-103)

## Main relay and air conditioning relay references

The relay map identifies the EGI main relay as item 4 and the circuit-opening relay as item 5. Section F covers inspection of both. Section U covers the A/C relay. (PDF p. 597, printed T-15)

The main relay should click as the key goes from OFF to ON. The F-139 test checks continuity between C and D. The contacts should be open without power and closed with 12 V on A and B grounded. Use the terminal drawing to identify each pin. (PDF p. 283, printed F-139)

## Catalytic converter inspection and floor heat

The exhaust index lists the catalytic converter as item 1 and sends both inspection and replacement inquiries to F-122. Check for deterioration, restriction and damaged welded insulation covers. Contact between a cover and the converter housing can overheat the vehicle floor. F-122 directs replacement work to the exhaust drawing on F-115. (PDF pp. 148 and 266, printed F-4 and F-122)

On the removal drawing the converter is item 2, between the front pipe and main silencer. Replace the gaskets at both ends. Mazda shows 40–55 N·m (30–41 ft-lb) for the fasteners at both converter flanges. (PDF p. 259, printed F-115)
