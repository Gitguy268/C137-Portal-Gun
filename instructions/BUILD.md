# Build notes · revision 01

This is a non-firing display prop. All light is from LEDs and the screen. The front discs are static green details. The dome is dry. Keep liquids away from the electronics.

## Prepare

- Open the five 3MF plates in models/print. Each uses one filament and fits a 220 × 220 mm bed with every part lying flat. For another bed size, use the STLs ending in -print once each. The files in models/stl keep their assembled positions for editing. Import in millimetres. Preserve the supplied scale. The tray measures 161 × 88 × 33 mm.
- Use grey PLA for the body, grip, seats and collar. Use charcoal for the fascia and rings, green translucent PETG for the three discs and dome, and frosted translucent material for the core. Plan for a 0.4 mm nozzle and 0.2 mm layers as starting points. Test optical diffusion and fit before a full run.
- Have compatible plastic adhesive for permanent joints, removable low-tack seam tape, two 1 mm thick removable foam pads and a metric ruler. Leave the cover removable.
- E1 is the M5StickS3 K150, 48 × 24 × 15 mm, with 1.14-inch 135 × 240 display, two programmable keys, built-in speaker and 250 mAh battery. E2 is Unit RGB U003, 32 × 24 × 8 mm with three SK6812 LEDs. Use a straight keyed HY2.0-4P lead. The nominal supplied length is 200 mm. Module dimensions come from the [manufacturer](../references/SOURCES.md). The screen position, key detail and cable curve are schematic.

## Align the body

1. Print BP-11 on landscape A4 or Letter at 100%. Measure between the outer ticks of the 50 mm ruler. Verify the cover pattern measures 147 × 88 mm and the fascia is 82 × 29 mm. Resolve scaling errors before using the sheet.
2. Print the tray floor down and cover flat. The print files already place the grip on its flat mounting face, the dome open end down and the core on its wide foot. Support the sweep of the grip. The dome roof and core overhangs may require support. Try a short test ring first. Keep faces flat and clean.
3. Put the flat end of 01 to the left when viewed from above. In BP-05 and BP-08, X increases toward the rounded rear. X zero is 83 mm from the flat tray end. Y zero is the width centre. Negative Y points toward the USB edge. The outside bottom is Z zero.
4. Bond 06 underneath at (+53, 0). Align the broad top face with the tray and sweep the free end toward the rear. Bond 07 at (+36, −3) and 08 at (−26, 0) on the 3 mm floor. The small seat is 14 mm high and the light seat 19 mm high. Confirm both land flat before bonding.
5. Centre 03 on the flat face with its lower edge 3 mm above the base. Place ring centres at 13, 39 and 65 mm across the fascia, halfway up. Centre the three 17 mm discs on the rings. Use BP-10 for paint. Leave pads, mating faces, ports and optical surfaces clear.
6. On 02, centre the 54 mm collar over the 36 mm circular opening. The 41 mm foot of 11 bridges the opening. The 48 mm dome sits inside the 49 mm collar bore, leaving 0.5 mm per side. Dry-fit, then bond the foot and rim to the cover. The visible bubbles in the browser illustrate the light effect.

## Load and check the effects

With the controller outside the prop, compile and upload using a USB data cable. This board target was compiled with Arduino CLI 1.6.0 on macOS. Replace PORT with the connected board's port. Upload replaces the sketch on that board.

```sh
export ARDUINO_BOARD_MANAGER_ADDITIONAL_URLS=https://static-cdn.m5stack.com/resource/arduino/package_m5stack_index.json
arduino-cli core update-index
arduino-cli core install m5stack:esp32@3.3.10
arduino-cli lib install M5GFX@0.3.1 M5Unified@0.3.1 "Adafruit NeoPixel@1.16.0"
arduino-cli compile -b m5stack:esp32:m5stack_sticks3 firmware/Portal
arduino-cli board list
arduino-cli upload -p PORT -b m5stack:esp32:m5stack_sticks3 firmware/Portal
```

Power down before connecting the keyed lead to the RGB **input**. The output remains unused. The firmware enables the StickS3's external 5 V output. Use its battery or USB-C. Never inject power through Grove. The speaker and battery require no separate wiring.

| Lead | StickS3 | Unit RGB |
| --- | --- | --- |
| Black | Ground | Ground |
| Red | 5 V out | 5 V in |
| Yellow | G9 | LED data in |
| White | G10 | Unused |

Check C-137 at startup. Tap key A once for a 1.1 second light pulse with a 750 ms synthesized sweep. Double tap to cycle C-137, C-500, E-616 and F-042. Hold to cycle volume 0–4. Triple tap or press B for brightness 1–4. Wait for the click sequence to resolve. After 60 seconds of inactivity the LEDs and backlight turn off. This is a reduced-power idle state and the processor stays awake. The first press of A or B only wakes the prop. Destination, volume and brightness are saved and return after a restart. Saving and waking are compiled but not yet tested on a device.

## Fit and service

1. Before applying pads, check the plug and cable at the USB end. There is 13.5 mm nominal space to the inside wall. Lead bodies and bend radii vary. If it binds, stop and revise the seat position and matching window together. Never force the lid down.
2. Fit E1 screen up on 07 and E2 light up on 08. StickS3 top height is nominally 33 mm with the 1 mm pad. The 26 × 50 mm cover opening gives 1 mm clearance per edge. E2 top is at 31 mm, 2 mm below the underside of the cover. These figures exclude local protrusions and manufacturing tolerances.
3. Route slack around the perimeter as sketched on BP-08, clear of the speaker, optics and cover seams. Check A is accessible. Retain the cover with removable tape across the long seams. Remove the cover for USB service. Keep the controller removable and avoid pressure on the battery.
4. Test controls, colour, audio, idle and wake on battery. If blank, wake with A and check power. If upside down, try rotation 3. For dark LEDs, power down and check the input end and G9. For silence, cycle out of mute and check the speaker is unobstructed. For upload failures, confirm the board target, port and data cable.

Record printer scaling, measured gaps, cable fit, grip joint strength, speaker audibility and runtime on the first physical prototype. None has been measured yet.
