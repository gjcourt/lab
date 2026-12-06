---
title: 'Scratch-Built Electric FSAE-Style Car'
number: '07-011'
category: 'cross-disciplinary'
difficulty: 'Hard'
time_commitment: 'Months'
target_skills:
  'Vehicle dynamics, suspension kinematics, TIG welding, HV battery design, CAN and embedded control'
status: 'Not Started'
---

# Scratch-Built Electric FSAE-Style Car

## Description

A single-seat, open-wheel electric racer with unequal-length double-wishbone suspension, sized like
a Formula SAE car, for track days, autocross and closed courses. Steel space frame, one rear motor
with a chain to a limited-slip differential, and a home-built accumulator, with the FSAE EV rulebook
as the safety baseline.

Design spec: [`_reference/fsae-ev/design-spec.md`](_reference/fsae-ev/design-spec.md).

The alternative, buying a used FSAE car (and building only the electric drivetrain or the data
system), is priced in
[`_reference/fsae-ev/used-car-price-survey.md`](_reference/fsae-ev/used-car-price-survey.md). The
buy-vs-build decision is open.

## Open questions

See the spec's Open decisions (D1–D8): accumulator voltage, motor/inverter, wheel size, rules
posture, venues, driver fit, workspace, and buy vs build.

## Exit Criteria

- Every safety system in spec §8 tested and passing before first HV power-up.
- Car passes a four-wheel brake lock test and verifies every shutdown path in the car.
- Completes a session at an autocross or track day.
