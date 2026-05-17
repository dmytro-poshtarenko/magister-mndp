"""Virtual-time web-server simulation for empirical Little's law validation."""

from __future__ import annotations

import random
import statistics
from dataclasses import dataclass


@dataclass(frozen=True)
class RequestRecord:
    """One simulated request lifecycle."""

    request_id: int
    arrival_time: float
    start_time: float
    end_time: float

    @property
    def processing_time(self) -> float:
        return self.end_time - self.start_time

    @property
    def response_time(self) -> float:
        return self.end_time - self.arrival_time


@dataclass(frozen=True)
class ActiveSample:
    """A sampled number of active requests in the system."""

    time: float
    active_requests: int


@dataclass(frozen=True)
class SimulationResult:
    """Raw empirical data from the virtual-time experiment."""

    target_arrival_rate: float
    target_response_time: float
    duration: float
    seed: int
    requests: list[RequestRecord]
    active_samples: list[ActiveSample]

    @property
    def completed_requests(self) -> int:
        return len(self.requests)

    @property
    def measured_arrival_rate(self) -> float:
        return self.completed_requests / self.duration

    @property
    def measured_response_time(self) -> float:
        return statistics.mean(request.response_time for request in self.requests)

    @property
    def measured_processing_time(self) -> float:
        return statistics.mean(request.processing_time for request in self.requests)

    @property
    def measured_active_requests(self) -> float:
        return statistics.mean(sample.active_requests for sample in self.active_samples)


@dataclass(frozen=True)
class VerificationResult:
    """Theory-practice comparison for Little's law."""

    l_theory: float
    lambda_measured: float
    w_measured: float
    l_calculated: float
    l_measured: float
    relative_error: float


def positive_gauss(rng: random.Random, mean: float, sigma: float) -> float:
    """Sample a normal value with a zero lower bound."""
    return max(0.0, rng.gauss(mean, sigma))


def active_count_at(requests: list[RequestRecord], sample_time: float) -> int:
    """Count requests present in the system at a sampled moment."""
    return sum(request.arrival_time <= sample_time < request.end_time for request in requests)


def simulate_server(
    *,
    arrival_rate: float = 50.0,
    response_time: float = 0.2,
    duration: float = 120.0,
    seed: int = 2026,
    sampling_interval: float = 1.0,
) -> SimulationResult:
    """Simulate a concurrent web server with Poisson arrivals in virtual time."""
    if arrival_rate <= 0:
        raise ValueError("arrival_rate must be positive")
    if response_time <= 0:
        raise ValueError("response_time must be positive")
    if duration <= 0:
        raise ValueError("duration must be positive")
    if sampling_interval <= 0:
        raise ValueError("sampling_interval must be positive")

    rng = random.Random(seed)
    current_time = 0.0
    request_id = 0
    requests: list[RequestRecord] = []

    while current_time < duration:
        current_time += rng.expovariate(arrival_rate)
        if current_time >= duration:
            break
        service_time = positive_gauss(rng, response_time, 0.1 * response_time)
        requests.append(
            RequestRecord(
                request_id=request_id,
                arrival_time=current_time,
                start_time=current_time,
                end_time=current_time + service_time,
            )
        )
        request_id += 1

    sample_times = [
        index * sampling_interval
        for index in range(1, int(duration / sampling_interval) + 1)
    ]
    active_samples = [
        ActiveSample(time=sample_time, active_requests=active_count_at(requests, sample_time))
        for sample_time in sample_times
    ]

    return SimulationResult(
        target_arrival_rate=arrival_rate,
        target_response_time=response_time,
        duration=duration,
        seed=seed,
        requests=requests,
        active_samples=active_samples,
    )


def verify_little_law(result: SimulationResult) -> VerificationResult:
    """Compare empirical measurements against Little's law."""
    l_theory = result.target_arrival_rate * result.target_response_time
    lambda_measured = result.measured_arrival_rate
    w_measured = result.measured_response_time
    l_calculated = lambda_measured * w_measured
    l_measured = result.measured_active_requests
    relative_error = abs(l_calculated - l_measured) / l_calculated
    return VerificationResult(
        l_theory=l_theory,
        lambda_measured=lambda_measured,
        w_measured=w_measured,
        l_calculated=l_calculated,
        l_measured=l_measured,
        relative_error=relative_error,
    )


def main() -> None:
    simulation = simulate_server()
    verification = verify_little_law(simulation)
    print(f"requests={simulation.completed_requests}")
    print(f"lambda_measured={verification.lambda_measured:.3f} requests/s")
    print(f"W_measured={verification.w_measured:.4f} s")
    print(f"L_theory={verification.l_theory:.3f}")
    print(f"L_calc={verification.l_calculated:.3f}")
    print(f"L_measured={verification.l_measured:.3f}")
    print(f"relative_error={verification.relative_error:.4f}")


if __name__ == "__main__":
    main()
