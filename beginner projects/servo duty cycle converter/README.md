# Servo Duty Cycle Converter

Convert servo angles into hardware-friendly PWM values.

## Core mapping
For a typical 50 Hz servo (20 ms period):
- 1.0 ms pulse -> 5.0% duty cycle
- 2.0 ms pulse -> 10.0% duty cycle
Correct linear interpolation:
duty = min_duty +(angle / 180.0) * (max_duty - min_duty)
Generalized form used by the script supports custom min/max angle, pulse width, and frequency.

## Run
python servo_duty_cycle_converter.py 90
python servo_duty_cycle_converter.py 37.5 --resolution-bits 10
python servo_duty_cycle_converter.py 120 --frequency 50 --min-pulse-ms 0.9 --max-pulse-ms 2.1 --resolution-bits 12

## Example output
Angle: 90.00 deg
Pulse width: 1.5000 ms
Duty cycle: 7.5000 %
PWM period: 20.0000 ms (50.00 Hz)
Counts (10-bit): 77/1023
