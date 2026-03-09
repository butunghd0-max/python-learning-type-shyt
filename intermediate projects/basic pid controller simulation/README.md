# Basic PID Controller Simulation

A discrete-time PID simulation in Python showing how `Kp`, `Ki`, and `Kd` affect response quality.

## What this models
- Controller: `u(t) = Kp*e + Ki*integral(e) + Kd*de/dt`
- Plant: first-order process (`dy/dt = (-y + gain*u)/tau`)
- Metrics: overshoot, settling time (2% band), steady-state error

## Setup
```powershell
python -m pip install matplotlib
```

## Run
```powershell
python pid_simulation.py
```

Custom gains:
```powershell
python pid_simulation.py --kp 2.5 --ki 1.0 --kd 0.6
```

Headless (metrics only):
```powershell
python pid_simulation.py --no-plot
```

## Parameters
- `--kp`: proportional gain
- `--ki`: integral gain
- `--kd`: derivative gain
- `--setpoint`: target output value
- `--duration`: total simulation time in seconds
- `--dt`: simulation step in seconds

## Tuning guide
1. Start with `Ki=0` and `Kd=0`. Increase `Kp` until response is fast but not unstable.
2. Add small `Kd` to reduce overshoot and oscillation.
3. Add `Ki` to remove steady-state error.
4. If oscillation grows over time, reduce `Ki` and/or widen integral limits in code.

## CAS-ready framing
- Creativity: computational model for autonomous stabilization.
- Activity: implementing and tuning closed-loop control logic.
- Reflection: compare trial runs by overshoot and settling time.
