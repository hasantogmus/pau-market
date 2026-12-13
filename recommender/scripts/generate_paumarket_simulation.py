#!/usr/bin/env python3
from __future__ import annotations

"""
Generate a clearly-labelled PAUMarket simulation dataset.

The output uses the same CSV contract as the real PAUMarket export:
  - paumarket_interactions.csv
  - paumarket_listings.csv

This data is intended for scale and model-behaviour tests only. It must not be
presented as real pilot data.
"""

import argparse
import csv
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


CATEGORIES = {
    "Elektronik": [
        "MacBook Air M2",
        "Logitech Kablosuz Mouse",
        "USB-C Hub",
        "Bluetooth Kulaklık",
        "Oyuncu Klavyesi",
        "Laptop Soğutucu",
        "iPad ve Kalem Seti",
        "HDMI Kablo",
    ],
    "Ders Kitabı": [
        "Calculus Ders Kitabı",
        "Veri Yapıları Kitabı",
        "Fizik Çözümlü Sorular",
        "Algoritma Notları",
        "Lineer Cebir Kitabı",
        "İngilizce Hazırlık Seti",
    ],
    "Giyim": [
        "Nike Ayakkabı",
        "Vans Old Skool",
        "Mont",
        "Sırt Çantası",
        "Sweatshirt",
        "Outdoor Bot",
    ],
    "Ev Eşyası": [
        "Kahve Makinesi",
        "Masa Lambası",
        "Çalışma Masası",
        "Termos",
        "Mini Raf",
        "Sandviç Makinesi",
    ],
    "Not / Özet": [
        "Veri Yapıları Ders Notu",
        "Final Özet Paketi",
        "Matematik Formül Kağıtları",
        "Vize Çalışma Notu",
        "Programlama Çıkmış Sorular",
    ],
    "Hobi": [
        "Klasik Gitar",
        "PlayStation Oyunu",
        "Masa Oyunu",
        "Roman Seti",
        "Kulaklık Standı",
        "Fotoğraf Makinesi Çantası",
    ],
    "Spor": [
        "Yoga Matı",
        "Dambıl Seti",
        "Bisiklet Kaskı",
        "Koşu Ayakkabısı",
        "Pilates Topu",
    ],
    "Diğer": [
        "Kalemlik",
        "Laptop Çantası",
        "Kampüs Organizer",
        "Defter Seti",
        "Poster Tüpü",
    ],
}

CONDITIONS = ["Sıfır", "Az Kullanılmış", "Çok Kullanılmış"]
EVENT_WEIGHTS = {
    "view": 1.0,
    "message": 2.0,
    "favorite": 3.0,
    "deal_request": 4.0,
    "deal_accepted": 4.5,
    "purchase": 5.0,
}


@dataclass(frozen=True)
class Listing:
    listing_id: int
    category: str
    condition: str
    price: int
    title: str
    description: str
    created_at: datetime


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a PAUMarket simulation CSV dataset for recommender scale tests."
    )
    parser.add_argument("--users", type=int, default=250)
    parser.add_argument("--items", type=int, default=180)
    parser.add_argument("--seed", type=int, default=2125)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("docs/recommender_runs/simulation_dataset"),
    )
    parser.add_argument(
        "--start-date",
        default="2026-04-01T08:00:00+00:00",
        help="ISO timestamp for the first simulated event.",
    )
    return parser.parse_args()


def pick_price(category: str, rng: random.Random) -> int:
    ranges = {
        "Elektronik": (150, 55000),
        "Ders Kitabı": (50, 900),
        "Giyim": (100, 4500),
        "Ev Eşyası": (80, 7000),
        "Not / Özet": (20, 500),
        "Hobi": (100, 25000),
        "Spor": (80, 6000),
        "Diğer": (20, 2500),
    }
    low, high = ranges[category]
    raw = rng.randint(low, high)
    return int(round(raw / 10) * 10)


def generate_listings(item_count: int, rng: random.Random, start: datetime) -> list[Listing]:
    categories = list(CATEGORIES)
    listings: list[Listing] = []

    for offset in range(item_count):
        category = categories[offset % len(categories)]
        base_title = rng.choice(CATEGORIES[category])
        condition = rng.choice(CONDITIONS)
        listing_id = 900001 + offset
        title = f"{base_title} #{offset + 1}"
        description = (
            f"{category} kategorisinde {condition.lower()} durumda kampüs içi teslim edilebilir "
            f"PAUMarket simülasyon ilanı."
        )
        created_at = start - timedelta(days=rng.randint(1, 45), hours=rng.randint(0, 23))
        listings.append(
            Listing(
                listing_id=listing_id,
                category=category,
                condition=condition,
                price=pick_price(category, rng),
                title=title,
                description=description,
                created_at=created_at,
            )
        )

    return listings


def build_user_profiles(user_count: int, rng: random.Random) -> dict[int, list[str]]:
    categories = list(CATEGORIES)
    profiles: dict[int, list[str]] = {}

    for index in range(user_count):
        user_id = 800001 + index
        primary = categories[index % len(categories)]
        secondary = rng.choice([category for category in categories if category != primary])
        tertiary = rng.choice([category for category in categories if category not in {primary, secondary}])
        profiles[user_id] = [primary, secondary, tertiary]

    return profiles


def event_sequence_for_interest(strength: float, rng: random.Random) -> list[str]:
    events = ["view"]

    if strength >= 0.35 and rng.random() < 0.85:
        events.append("favorite")
    if strength >= 0.55 and rng.random() < 0.55:
        events.append("message")
    if strength >= 0.72 and rng.random() < 0.30:
        events.append("deal_request")
    if strength >= 0.86 and rng.random() < 0.18:
        events.append("deal_accepted")
    if strength >= 0.92 and rng.random() < 0.10:
        events.append("purchase")

    return events


def generate_interactions(
    listings: list[Listing],
    profiles: dict[int, list[str]],
    rng: random.Random,
    start: datetime,
) -> list[dict[str, object]]:
    by_category: dict[str, list[Listing]] = {}
    for listing in listings:
        by_category.setdefault(listing.category, []).append(listing)

    rows: list[dict[str, object]] = []
    current_time = start

    for user_id, preferred_categories in profiles.items():
        user_seen_pairs: set[tuple[int, str]] = set()
        session_count = rng.randint(16, 28)

        for session_index in range(session_count):
            category_roll = rng.random()
            if category_roll < 0.72:
                category = preferred_categories[0]
                strength_base = rng.uniform(0.55, 0.98)
            elif category_roll < 0.92:
                category = preferred_categories[1]
                strength_base = rng.uniform(0.35, 0.82)
            else:
                category = rng.choice(list(CATEGORIES))
                strength_base = rng.uniform(0.10, 0.45)

            listing = rng.choice(by_category[category])
            strength = min(1.0, strength_base + (0.04 * (session_index / max(session_count, 1))))

            for event in event_sequence_for_interest(strength, rng):
                key = (listing.listing_id, event)
                if key in user_seen_pairs:
                    continue
                user_seen_pairs.add(key)

                current_time += timedelta(seconds=rng.randint(25, 240))
                rows.append(
                    {
                        "user_id": user_id,
                        "listing_id": listing.listing_id,
                        "event": event,
                        "timestamp": current_time.isoformat().replace("+00:00", "Z"),
                        "weight": EVENT_WEIGHTS[event],
                    }
                )

        # Keep every user active across the time span so the global time split
        # still leaves warm users in the test set.
        for category in preferred_categories[:2]:
            for listing in rng.sample(by_category[category], k=min(2, len(by_category[category]))):
                for event in ("view", "favorite"):
                    key = (listing.listing_id, event)
                    if key in user_seen_pairs:
                        continue
                    user_seen_pairs.add(key)
                    current_time += timedelta(seconds=rng.randint(25, 240))
                    rows.append(
                        {
                            "user_id": user_id,
                            "listing_id": listing.listing_id,
                            "event": event,
                            "timestamp": current_time.isoformat().replace("+00:00", "Z"),
                            "weight": EVENT_WEIGHTS[event],
                        }
                    )

    # The PAUMarket preprocessor uses a global time-based split. If all events
    # for user A are written before user B, the test fold may contain mostly
    # users unseen in train. Shuffling before assigning timestamps keeps the
    # simulation temporal while ensuring many users appear in both folds.
    rng.shuffle(rows)
    current_time = start
    for row in rows:
        current_time += timedelta(seconds=rng.randint(15, 180))
        row["timestamp"] = current_time.isoformat().replace("+00:00", "Z")

    return rows


def write_outputs(output_dir: Path, listings: list[Listing], interactions: list[dict[str, object]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    listings_file = output_dir / "paumarket_listings.csv"
    interactions_file = output_dir / "paumarket_interactions.csv"
    summary_file = output_dir / "simulation_summary.md"

    with listings_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "listing_id",
                "category",
                "condition",
                "price",
                "title",
                "description",
                "is_active",
                "is_sold",
                "created_at",
            ],
        )
        writer.writeheader()
        for listing in listings:
            writer.writerow(
                {
                    "listing_id": listing.listing_id,
                    "category": listing.category,
                    "condition": listing.condition,
                    "price": listing.price,
                    "title": listing.title,
                    "description": listing.description,
                    "is_active": "true",
                    "is_sold": "false",
                    "created_at": listing.created_at.isoformat().replace("+00:00", "Z"),
                }
            )

    with interactions_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["user_id", "listing_id", "event", "timestamp", "weight"],
        )
        writer.writeheader()
        writer.writerows(interactions)

    event_counts: dict[str, int] = {}
    for row in interactions:
        event_counts[str(row["event"])] = event_counts.get(str(row["event"]), 0) + 1

    summary_file.write_text(
        "\n".join(
            [
                "# PAUMarket Recommender Simulation Dataset",
                "",
                "Bu veri seti gerçek pilot veri değildir. Ölçek ve model davranışı testi için üretilmiştir.",
                "",
                f"- Users: {len({row['user_id'] for row in interactions}):,}",
                f"- Listings: {len(listings):,}",
                f"- Interactions: {len(interactions):,}",
                f"- Categories: {len(CATEGORIES):,}",
                f"- Event distribution: {event_counts}",
                "",
                "Poster/Sunum etiketi: Simülasyon verisi ile ölçek testi.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Saved listings: {listings_file}")
    print(f"Saved interactions: {interactions_file}")
    print(f"Saved summary: {summary_file}")


def main() -> None:
    args = parse_args()
    rng = random.Random(args.seed)
    start = datetime.fromisoformat(args.start_date.replace("Z", "+00:00")).astimezone(timezone.utc)

    listings = generate_listings(args.items, rng, start)
    profiles = build_user_profiles(args.users, rng)
    interactions = generate_interactions(listings, profiles, rng, start)
    write_outputs(args.output_dir, listings, interactions)


if __name__ == "__main__":
    main()
