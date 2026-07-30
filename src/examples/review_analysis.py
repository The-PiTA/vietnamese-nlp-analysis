"""Analyse Vietnamese reviews and social-media comments.

Runs one pass of the toolkit over each comment -- word segmentation, POS
tagging, named-entity recognition and sentiment -- then aggregates the batch
into the numbers you actually want from review data: how opinion splits, and
which places and organisations get mentioned.

Usage:
    python examples/review_analysis.py                 # built-in sample batch
    python examples/review_analysis.py reviews.txt     # one comment per line
    cat reviews.txt | python examples/review_analysis.py -

Accuracy of the bundled general models
--------------------------------------
Word segmentation and POS tagging hold up well on this kind of text. The
general `sentiment` and `ner` models do not, and the sample batch below is
enough to show it -- see examples/README.md for the measured output.

Treat this script as a working wiring diagram for the pipeline, not as a
component to put in front of users unchanged. For anything that depends on the
labels being right, fine-tune on in-domain data (PhoBERT is the usual starting
point) and keep this as the harness you swap the model into.
"""

from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass, field

from underthesea import ner, pos_tag, sentiment, word_tokenize

# Travel and product comments of the kind this pipeline is meant for.
SAMPLE_REVIEWS = [
    "Khách sạn ở Đà Nẵng rất sạch sẽ, nhân viên thân thiện, sẽ quay lại lần sau.",
    "Đồ ăn ở Hội An ngon nhưng giá hơi cao so với chất lượng.",
    "Phòng bẩn, điều hoà không mát, nhân viên lễ tân thái độ rất kém.",
    "Tour đi Vịnh Hạ Long của công ty Saigontourist tổ chức khá chuyên nghiệp.",
    "Bãi biển Nha Trang đông quá, không còn yên tĩnh như mấy năm trước.",
]

# NER tags underthesea emits; the tuple layout is (word, pos, chunk, entity).
_ENTITY_LABELS = {"LOC": "địa điểm", "ORG": "tổ chức", "PER": "người"}


@dataclass
class Analysis:
    text: str
    tokens: list[str]
    sentiment: str | None
    entities: list[tuple[str, str]] = field(default_factory=list)


def extract_entities(text: str) -> list[tuple[str, str]]:
    """Return [(surface_form, entity_type)] from underthesea's IOB output.

    Consecutive B-/I- rows of the same type are joined back into one span, so
    "Vịnh Hạ Long" comes out whole rather than as three separate hits.
    """
    spans: list[tuple[str, str]] = []
    current: list[str] = []
    current_type: str | None = None

    for row in ner(text):
        word, tag = row[0], row[-1]
        if tag.startswith("B-"):
            if current and current_type:
                spans.append((" ".join(current), current_type))
            current, current_type = [word], tag[2:]
        elif tag.startswith("I-") and current_type == tag[2:]:
            current.append(word)
        else:
            if current and current_type:
                spans.append((" ".join(current), current_type))
            current, current_type = [], None

    if current and current_type:
        spans.append((" ".join(current), current_type))
    return spans


def analyse(text: str) -> Analysis:
    return Analysis(
        text=text,
        tokens=word_tokenize(text),
        # sentiment() is trained on review-style text and returns
        # positive/negative (or None when it will not commit).
        sentiment=sentiment(text),
        entities=extract_entities(text),
    )


def print_one(index: int, result: Analysis) -> None:
    print(f"[{index}] {result.text}")
    print(f"     cảm xúc : {result.sentiment or 'không xác định'}")
    print(f"     tách từ : {' | '.join(result.tokens)}")
    if result.entities:
        rendered = ", ".join(
            f"{surface} ({_ENTITY_LABELS.get(kind, kind)})"
            for surface, kind in result.entities
        )
        print(f"     thực thể: {rendered}")
    print()


def print_summary(results: list[Analysis]) -> None:
    print("=" * 62)
    print(f"Tổng: {len(results)} bình luận")

    counts = Counter(r.sentiment or "không xác định" for r in results)
    print("\nPhân bố cảm xúc")
    for label, n in counts.most_common():
        bar = "#" * n
        print(f"  {label:<18} {n:>3}  {bar}")

    places = Counter(
        surface for r in results for surface, kind in r.entities if kind == "LOC"
    )
    if places:
        print("\nĐịa điểm được nhắc nhiều nhất")
        for surface, n in places.most_common(5):
            print(f"  {surface:<24} {n}")

    orgs = Counter(
        surface for r in results for surface, kind in r.entities if kind == "ORG"
    )
    if orgs:
        print("\nTổ chức được nhắc đến")
        for surface, n in orgs.most_common(5):
            print(f"  {surface:<24} {n}")


def read_reviews(argv: list[str]) -> list[str]:
    if not argv:
        return SAMPLE_REVIEWS
    if argv[0] == "-":
        return [line.strip() for line in sys.stdin if line.strip()]
    with open(argv[0], encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def main() -> None:
    reviews = read_reviews(sys.argv[1:])
    if not reviews:
        print("Không có bình luận nào để phân tích.", file=sys.stderr)
        raise SystemExit(1)

    results = [analyse(text) for text in reviews]
    for i, result in enumerate(results, 1):
        print_one(i, result)
    print_summary(results)

    # POS tagging is part of the pipeline this example advertises; show it once
    # rather than for every comment, where it would drown out the rest.
    print("\nVí dụ gán nhãn từ loại (bình luận đầu tiên)")
    for word, tag in pos_tag(reviews[0]):
        print(f"  {word:<16} {tag}")


if __name__ == "__main__":
    main()
