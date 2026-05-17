"""News aggregator synthesized from independent sources, strategies, and observers.

The module is intentionally deterministic: RSS, social API, and website sources are
represented by in-memory adapters so integration tests do not depend on the network.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from enum import StrEnum
from typing import Protocol


class SourceType(StrEnum):
    """Supported external source categories."""

    RSS = "rss"
    SOCIAL_API = "social_api"
    WEBSITE = "website"


@dataclass(frozen=True)
class NewsItem:
    """Normalized news item produced by any source adapter."""

    title: str
    url: str
    published_at: datetime
    source: str = "unknown"
    source_type: SourceType = SourceType.WEBSITE
    summary: str = ""
    tags: tuple[str, ...] = ()
    score: float = 0.0

    def normalized_key(self) -> tuple[str, str]:
        """Return a stable key for duplicate detection."""
        return (self.url.strip().lower(), self.title.strip().lower())


@dataclass(frozen=True)
class SourceConfig:
    """Configuration used by the source factory."""

    name: str
    source_type: SourceType
    items: tuple[NewsItem, ...]


@dataclass(frozen=True)
class AggregationEvent:
    """Event emitted by the aggregator for observers."""

    name: str
    message: str
    item_count: int = 0
    source: str | None = None


class NewsSource(ABC):
    """Common interface for all source adapters."""

    def __init__(self, name: str, source_type: SourceType, items: tuple[NewsItem, ...]) -> None:
        self.name = name
        self.source_type = source_type
        self._items = items

    @abstractmethod
    def fetch(self) -> list[NewsItem]:
        """Fetch and normalize items from the source."""

    def _normalized_items(self) -> list[NewsItem]:
        return [
            replace(item, source=self.name, source_type=self.source_type)
            for item in self._items
        ]


class RSSSource(NewsSource):
    """Adapter for RSS feeds."""

    def fetch(self) -> list[NewsItem]:
        return self._normalized_items()


class SocialAPISource(NewsSource):
    """Adapter for social network API responses."""

    def fetch(self) -> list[NewsItem]:
        return self._normalized_items()


class WebsiteSource(NewsSource):
    """Adapter for parsed website pages."""

    def fetch(self) -> list[NewsItem]:
        return self._normalized_items()


class SourceFactory:
    """Factory Method implementation for source adapters."""

    @staticmethod
    def create(config: SourceConfig) -> NewsSource:
        if config.source_type == SourceType.RSS:
            return RSSSource(config.name, config.source_type, config.items)
        if config.source_type == SourceType.SOCIAL_API:
            return SocialAPISource(config.name, config.source_type, config.items)
        if config.source_type == SourceType.WEBSITE:
            return WebsiteSource(config.name, config.source_type, config.items)
        raise ValueError(f"Unsupported source type: {config.source_type}")


class DeduplicationStrategy(ABC):
    """Strategy interface for duplicate removal."""

    @abstractmethod
    def apply(self, items: list[NewsItem]) -> list[NewsItem]:
        """Return a list without duplicates."""


class UrlTitleDeduplicationStrategy(DeduplicationStrategy):
    """Remove duplicates by URL and title while preserving source priority."""

    def apply(self, items: list[NewsItem]) -> list[NewsItem]:
        seen: set[tuple[str, str]] = set()
        unique: list[NewsItem] = []
        for item in items:
            key = item.normalized_key()
            if key in seen:
                continue
            seen.add(key)
            unique.append(item)
        return unique


class TitleOnlyDeduplicationStrategy(DeduplicationStrategy):
    """Alternative strategy used to show that behavior can change at runtime."""

    def apply(self, items: list[NewsItem]) -> list[NewsItem]:
        seen: set[str] = set()
        unique: list[NewsItem] = []
        for item in items:
            key = item.title.strip().lower()
            if key in seen:
                continue
            seen.add(key)
            unique.append(item)
        return unique


class RankingStrategy(ABC):
    """Strategy interface for ordering aggregated news."""

    @abstractmethod
    def rank(self, items: list[NewsItem]) -> list[NewsItem]:
        """Return ranked items."""


class KeywordRankingStrategy(RankingStrategy):
    """Rank items by keyword relevance and recency."""

    def __init__(self, keywords: tuple[str, ...]) -> None:
        self.keywords = tuple(keyword.lower() for keyword in keywords)

    def rank(self, items: list[NewsItem]) -> list[NewsItem]:
        scored = [replace(item, score=self._score(item)) for item in items]
        return sorted(scored, key=lambda item: (item.score, item.published_at), reverse=True)

    def _score(self, item: NewsItem) -> float:
        text = " ".join((item.title, item.summary, " ".join(item.tags))).lower()
        keyword_score = sum(2.0 for keyword in self.keywords if keyword in text)
        tag_score = len(set(item.tags) & set(self.keywords)) * 1.5
        source_bonus = {
            SourceType.RSS: 0.2,
            SourceType.SOCIAL_API: 0.1,
            SourceType.WEBSITE: 0.0,
        }[item.source_type]
        return keyword_score + tag_score + source_bonus


class ChronologicalRankingStrategy(RankingStrategy):
    """Alternative strategy for experiments with replaceable behavior."""

    def rank(self, items: list[NewsItem]) -> list[NewsItem]:
        return sorted(items, key=lambda item: item.published_at, reverse=True)


class AggregationObserver(Protocol):
    """Observer interface used by the aggregator."""

    def update(self, event: AggregationEvent) -> None:
        """Receive an aggregation event."""


class MemoryObserver:
    """In-memory observer suitable for tests and reports."""

    def __init__(self) -> None:
        self.events: list[AggregationEvent] = []

    def update(self, event: AggregationEvent) -> None:
        self.events.append(event)


class NewsAggregator:
    """Context that synthesizes sources, strategies, and observers."""

    def __init__(
        self,
        sources: list[NewsSource],
        deduplication_strategy: DeduplicationStrategy,
        ranking_strategy: RankingStrategy,
        observers: list[AggregationObserver] | None = None,
    ) -> None:
        self.sources = sources
        self.deduplication_strategy = deduplication_strategy
        self.ranking_strategy = ranking_strategy
        self.observers = observers or []

    @classmethod
    def from_configs(
        cls,
        configs: list[SourceConfig],
        deduplication_strategy: DeduplicationStrategy,
        ranking_strategy: RankingStrategy,
        observers: list[AggregationObserver] | None = None,
    ) -> NewsAggregator:
        sources = [SourceFactory.create(config) for config in configs]
        return cls(sources, deduplication_strategy, ranking_strategy, observers)

    def set_deduplication_strategy(self, strategy: DeduplicationStrategy) -> None:
        self.deduplication_strategy = strategy

    def set_ranking_strategy(self, strategy: RankingStrategy) -> None:
        self.ranking_strategy = strategy

    def aggregate(self, limit: int | None = None) -> list[NewsItem]:
        self._notify(AggregationEvent("aggregation_started", "Aggregation started"))
        fetched: list[NewsItem] = []
        for source in self.sources:
            source_items = source.fetch()
            fetched.extend(source_items)
            self._notify(
                AggregationEvent(
                    "source_fetched",
                    "Source fetched",
                    item_count=len(source_items),
                    source=source.name,
                )
            )
        unique = self.deduplication_strategy.apply(fetched)
        self._notify(
            AggregationEvent(
                "deduplicated",
                "Duplicates removed",
                item_count=len(unique),
            )
        )
        ranked = self.ranking_strategy.rank(unique)
        result = ranked[:limit] if limit is not None else ranked
        self._notify(
            AggregationEvent(
                "aggregation_completed",
                "Aggregation completed",
                item_count=len(result),
            )
        )
        return result

    def _notify(self, event: AggregationEvent) -> None:
        for observer in self.observers:
            observer.update(event)


def _dt(value: str) -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=UTC)


def demo_source_configs() -> list[SourceConfig]:
    """Return deterministic sources used by the report and tests."""
    duplicate_rss = NewsItem(
        title="Open data portal adds AI news category",
        url="https://example.org/news/open-data-ai",
        published_at=_dt("2026-05-09T09:00:00"),
        summary="Public datasets are grouped for faster analytical monitoring.",
        tags=("ai", "data", "portal"),
    )
    return [
        SourceConfig(
            name="City RSS",
            source_type=SourceType.RSS,
            items=(
                duplicate_rss,
                NewsItem(
                    title="University launches software research lab",
                    url="https://example.org/rss/research-lab",
                    published_at=_dt("2026-05-09T08:30:00"),
                    summary="The lab focuses on software architecture and data analysis.",
                    tags=("software", "research"),
                ),
            ),
        ),
        SourceConfig(
            name="Social Trends API",
            source_type=SourceType.SOCIAL_API,
            items=(
                NewsItem(
                    title="Open data portal adds AI news category",
                    url="https://example.org/news/open-data-ai",
                    published_at=_dt("2026-05-09T09:05:00"),
                    summary="Social posts discuss the new public data feed.",
                    tags=("ai", "social", "data"),
                ),
                NewsItem(
                    title="Developers discuss aggregator reliability",
                    url="https://social.example/posts/aggregator-reliability",
                    published_at=_dt("2026-05-09T07:40:00"),
                    summary="Engineers compare polling and event-driven ingestion.",
                    tags=("aggregator", "reliability"),
                ),
            ),
        ),
        SourceConfig(
            name="Tech Website",
            source_type=SourceType.WEBSITE,
            items=(
                NewsItem(
                    title="Local media tests automated tagging",
                    url="https://example.net/articles/automated-tagging",
                    published_at=_dt("2026-05-09T06:10:00"),
                    summary="A web newsroom tests tags for search and recommendations.",
                    tags=("media", "automation"),
                ),
                NewsItem(
                    title="RSS monitoring improves newsroom workflow",
                    url="https://example.net/articles/rss-monitoring",
                    published_at=_dt("2026-05-08T21:15:00"),
                    summary="Editors receive unified updates from multiple feeds.",
                    tags=("rss", "workflow"),
                ),
            ),
        ),
    ]


def build_demo_aggregator(observer: MemoryObserver | None = None) -> NewsAggregator:
    """Build the demo system used as the laboratory object."""
    return NewsAggregator.from_configs(
        demo_source_configs(),
        deduplication_strategy=UrlTitleDeduplicationStrategy(),
        ranking_strategy=KeywordRankingStrategy(("ai", "data", "aggregator", "software")),
        observers=[observer] if observer is not None else [],
    )


def main() -> None:
    observer = MemoryObserver()
    aggregator = build_demo_aggregator(observer)
    items = aggregator.aggregate()
    print("Aggregated news feed")
    print("====================")
    for index, item in enumerate(items, start=1):
        print(f"{index}. [{item.source}] {item.title} ({item.score:.1f})")
    print(f"Events emitted: {len(observer.events)}")


if __name__ == "__main__":
    main()
