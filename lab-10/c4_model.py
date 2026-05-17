"""C4 model data for Lab 10."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class C4Element:
    """One C4 model node."""

    identifier: str
    name: str
    element_type: str
    description: str


@dataclass(frozen=True)
class C4Relation:
    """Directed relation between C4 nodes."""

    source: str
    target: str
    label: str


@dataclass(frozen=True)
class C4Level:
    """One C4 level: Context, Containers, or Components."""

    name: str
    elements: list[C4Element]
    relations: list[C4Relation]


@dataclass(frozen=True)
class Bottleneck:
    """Architectural risk that needs further research."""

    component: str
    risk: str
    research_direction: str


def context_level() -> C4Level:
    """Return C4 Level 1 for Drone Fleet Management System."""
    elements = [
        C4Element("operator", "Fleet Operator", "Person", "Plans missions and monitors drones."),
        C4Element("system", "Drone Fleet Management System", "System", "Coordinates missions."),
        C4Element("drone", "Autonomous Drones", "External System", "Execute flight commands."),
        C4Element("weather", "Weather API", "External System", "Provides weather forecasts."),
        C4Element("maps", "Map Provider", "External System", "Provides maps and no-fly zones."),
        C4Element("auth", "Identity Provider", "External System", "Authenticates users."),
        C4Element(
            "emergency",
            "Emergency Notification Service",
            "External System",
            "Sends safety alerts.",
        ),
    ]
    relations = [
        C4Relation("operator", "system", "creates missions and reviews telemetry"),
        C4Relation("system", "drone", "sends commands and receives telemetry"),
        C4Relation("system", "weather", "requests flight risk forecast"),
        C4Relation("system", "maps", "loads geofences and terrain data"),
        C4Relation("operator", "auth", "signs in"),
        C4Relation("system", "emergency", "publishes emergency alerts"),
    ]
    return C4Level("Context", elements, relations)


def container_level() -> C4Level:
    """Return C4 Level 2 containers."""
    elements = [
        C4Element("web", "Web Dashboard", "Web App", "Mission planning UI."),
        C4Element("mobile", "Mobile Field App", "Mobile App", "Field operator interface."),
        C4Element("gateway", "API Gateway", "Container", "Single API entry point."),
        C4Element("planning", "Mission Planning Service", "Service", "Builds safe routes."),
        C4Element("telemetry", "Telemetry Ingestion Service", "Service", "Processes drone events."),
        C4Element("dispatcher", "Command Dispatcher", "Service", "Sends commands to drones."),
        C4Element("broker", "Message Broker", "Infrastructure", "Streams telemetry and commands."),
        C4Element("database", "Fleet Database", "Database", "Stores missions and telemetry."),
    ]
    relations = [
        C4Relation("web", "gateway", "uses HTTPS API"),
        C4Relation("mobile", "gateway", "uses HTTPS API"),
        C4Relation("gateway", "planning", "creates missions"),
        C4Relation("gateway", "telemetry", "queries telemetry"),
        C4Relation("planning", "database", "stores planned missions"),
        C4Relation("planning", "broker", "publishes approved mission"),
        C4Relation("broker", "dispatcher", "delivers command events"),
        C4Relation("dispatcher", "broker", "publishes command status"),
        C4Relation("telemetry", "broker", "subscribes to telemetry events"),
        C4Relation("telemetry", "database", "stores telemetry snapshots"),
    ]
    return C4Level("Containers", elements, relations)


def component_level() -> C4Level:
    """Return C4 Level 3 components for Mission Planning Service."""
    elements = [
        C4Element("controller", "Mission Controller", "Component", "Receives planning requests."),
        C4Element("optimizer", "Route Optimizer", "Component", "Builds energy-aware routes."),
        C4Element("validator", "No-Fly-Zone Validator", "Component", "Checks regulatory zones."),
        C4Element("repository", "Mission Repository", "Component", "Persists mission drafts."),
        C4Element("weather_adapter", "Weather Risk Adapter", "Component", "Normalizes forecasts."),
        C4Element("publisher", "Command Publisher", "Component", "Publishes approved routes."),
    ]
    relations = [
        C4Relation("controller", "optimizer", "requests route candidates"),
        C4Relation("optimizer", "validator", "validates route geometry"),
        C4Relation("optimizer", "weather_adapter", "requests weather risk"),
        C4Relation("controller", "repository", "saves mission"),
        C4Relation("controller", "publisher", "publishes approved mission"),
    ]
    return C4Level("Components", elements, relations)


def bottlenecks() -> list[Bottleneck]:
    """Return architectural bottlenecks for the report."""
    return [
        Bottleneck(
            "Message Broker",
            "Telemetry and command streams converge in one infrastructure component.",
            "Evaluate throughput, partitioning, and backpressure under peak drone load.",
        ),
        Bottleneck(
            "Command Dispatcher",
            "Delayed commands can affect flight safety and mission reliability.",
            "Study priority queues, retries, and idempotent command delivery.",
        ),
        Bottleneck(
            "Route Optimizer",
            "Route planning is CPU-heavy when weather and no-fly zones change.",
            "Benchmark caching and parallel optimization strategies.",
        ),
        Bottleneck(
            "Weather API",
            "External forecast availability can block mission approval.",
            "Design fallback forecasts and stale-data tolerance rules.",
        ),
    ]


def all_levels() -> list[C4Level]:
    """Return all required C4 levels."""
    return [context_level(), container_level(), component_level()]


def main() -> None:
    for level in all_levels():
        print(f"{level.name}: {len(level.elements)} elements, {len(level.relations)} relations")
    print(f"Bottlenecks: {len(bottlenecks())}")


if __name__ == "__main__":
    main()
