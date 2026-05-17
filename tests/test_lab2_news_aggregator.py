"""Integration checks for the Lab 2 news aggregator synthesis."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_MODULE_PATH = Path(__file__).resolve().parents[1] / "lab-2" / "news_aggregator.py"
_SPEC = importlib.util.spec_from_file_location("lab2_news_aggregator", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
news = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = news
_SPEC.loader.exec_module(news)


def test_integration_collects_sources_and_removes_duplicate_url() -> None:
    observer = news.MemoryObserver()
    aggregator = news.build_demo_aggregator(observer)

    result = aggregator.aggregate()

    assert len(result) == 5
    assert {item.source_type for item in result} == {
        news.SourceType.RSS,
        news.SourceType.SOCIAL_API,
        news.SourceType.WEBSITE,
    }
    urls = [item.url for item in result]
    assert urls.count("https://example.org/news/open-data-ai") == 1
    assert observer.events[0].name == "aggregation_started"
    assert observer.events[-1].name == "aggregation_completed"
    assert [event.name for event in observer.events].count("source_fetched") == 3


def test_keyword_strategy_places_relevant_item_first() -> None:
    aggregator = news.build_demo_aggregator()

    result = aggregator.aggregate()

    assert result[0].title == "Open data portal adds AI news category"
    assert result[0].score > result[-1].score


def test_strategy_replacement_keeps_aggregator_contract() -> None:
    aggregator = news.build_demo_aggregator()

    ranked_by_keywords = aggregator.aggregate()
    aggregator.set_ranking_strategy(news.ChronologicalRankingStrategy())
    ranked_by_time = aggregator.aggregate()

    assert len(ranked_by_keywords) == len(ranked_by_time)
    assert ranked_by_time[0].published_at >= ranked_by_time[-1].published_at
    assert {item.normalized_key() for item in ranked_by_keywords} == {
        item.normalized_key() for item in ranked_by_time
    }


def test_deduplication_strategy_can_be_replaced() -> None:
    configs = news.demo_source_configs()
    observer = news.MemoryObserver()
    aggregator = news.NewsAggregator.from_configs(
        configs,
        deduplication_strategy=news.TitleOnlyDeduplicationStrategy(),
        ranking_strategy=news.ChronologicalRankingStrategy(),
        observers=[observer],
    )

    result = aggregator.aggregate()

    titles = [item.title for item in result]
    assert len(titles) == len(set(titles))
    assert observer.events[-1].item_count == len(result)


def test_limit_returns_top_items_without_changing_pipeline() -> None:
    observer = news.MemoryObserver()
    aggregator = news.build_demo_aggregator(observer)

    result = aggregator.aggregate(limit=3)

    assert len(result) == 3
    assert observer.events[-1].item_count == 3
