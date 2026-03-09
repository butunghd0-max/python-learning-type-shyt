from __future__ import annotations
import argparse
from dataclasses import dataclass
from typing import List, Tuple
import matplotlib.pyplot as plt
@dataclass
class PIDController:
    kp: float
    ki: float
    kd: float
    output_min: float = -10.0
    output_max: float = 10.0
    integral_min: float = -20.0
    integral_max: float = 20.0
    integral: float = 0.0
    prev_error: float = 0.0
    is_first_step: bool = True
    def update(self, error: float, dt: float) -> float:
        p_term = self.kp * error

        self.integral += error * dt
        self.integral = max(self.integral_min, min(self.integral, self.integral_max))
        i_term = self.ki * self.integral

        if self.is_first_step:
            derivative = 0.0
            self.is_first_step = False
        else:
            derivative = (error - self.prev_error) / dt
        d_term = self.kd * derivative

        self.prev_error = error

        output = p_term + i_term + d_term
        return max(self.output_min, min(output, self.output_max))


@dataclass
class FirstOrderPlant:
    tau: float
    gain: float
    y: float = 0.0

    def update(self, u: float, dt: float) -> float:
        # First-order process: dy/dt = (-y + gain*u) / tau
        dy = (-self.y + self.gain * u) / self.tau
        self.y += dy * dt
        return self.y


def compute_metrics(
    times: List[float],
    values: List[float],
    setpoint: float,
    settling_band: float = 0.02,
) -> Tuple[float, float | None, float]:
    peak = max(values)
    overshoot_pct = max(0.0, ((peak - setpoint) / setpoint) * 100.0) if setpoint != 0 else 0.0

    lower = setpoint * (1 - settling_band)
    upper = setpoint * (1 + settling_band)

    settling_time = None
    for i in range(len(values)):
        window = values[i:]
        if all(lower <= v <= upper for v in window):
            settling_time = times[i]
            break

    steady_state_error = abs(setpoint - values[-1])
    return overshoot_pct, settling_time, steady_state_error


def run_simulation(
    kp: float,
    ki: float,
    kd: float,
    setpoint: float,
    duration: float,
    dt: float,
) -> Tuple[List[float], List[float], List[float], List[float]]:
    pid = PIDController(kp=kp, ki=ki, kd=kd)
    plant = FirstOrderPlant(tau=1.2, gain=1.0)

    times: List[float] = []
    outputs: List[float] = []
    controls: List[float] = []
    errors: List[float] = []

    t = 0.0
    while t <= duration:
        error = setpoint - plant.y
        u = pid.update(error=error, dt=dt)
        y = plant.update(u=u, dt=dt)

        times.append(t)
        outputs.append(y)
        controls.append(u)
        errors.append(error)

        t += dt

    return times, outputs, controls, errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Discrete PID controller simulation")
    parser.add_argument("--kp", type=float, default=2.0, help="Proportional gain")
    parser.add_argument("--ki", type=float, default=0.8, help="Integral gain")
    parser.add_argument("--kd", type=float, default=0.4, help="Derivative gain")
    parser.add_argument("--setpoint", type=float, default=10.0, help="Target process value")
    parser.add_argument("--duration", type=float, default=12.0, help="Simulation time in seconds")
    parser.add_argument("--dt", type=float, default=0.02, help="Simulation step in seconds")
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Disable plots and print metrics only",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()

    times, outputs, controls, errors = run_simulation(
        kp=args.kp,
        ki=args.ki,
        kd=args.kd,
        setpoint=args.setpoint,
        duration=args.duration,
        dt=args.dt,
    )

    overshoot_pct, settling_time, steady_state_error = compute_metrics(
        times=times,
        values=outputs,
        setpoint=args.setpoint,
    )

    print("PID Simulation Results")
    print(f"Kp={args.kp:.3f}, Ki={args.ki:.3f}, Kd={args.kd:.3f}")
    print(f"Setpoint: {args.setpoint:.3f}")
    print(f"Overshoot: {overshoot_pct:.2f}%")
    if settling_time is None:
        print("Settling time (2% band): Not settled in simulation window")
    else:
        print(f"Settling time (2% band): {settling_time:.2f}s")
    print(f"Steady-state error: {steady_state_error:.4f}")

    if args.no_plot:
        return

    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)

    axes[0].plot(times, outputs, label="Process Variable", linewidth=2)
    axes[0].axhline(args.setpoint, color="tab:red", linestyle="--", label="Setpoint")
    axes[0].set_ylabel("Output")
    axes[0].legend(loc="best")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(times, controls, color="tab:green", label="Control Signal")
    axes[1].set_ylabel("Control")
    axes[1].legend(loc="best")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(times, errors, color="tab:orange", label="Error")
    axes[2].set_ylabel("Error")
    axes[2].set_xlabel("Time (s)")
    axes[2].legend(loc="best")
    axes[2].grid(True, alpha=0.3)

    fig.suptitle("PID Response")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
