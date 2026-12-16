"""Build immutable text and citation features from strict historical cuts."""

import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

COURTS = ("Lark", "Mica")
TOPICS = ("moorings", "signals", "permits")
STOP = frozenset(
    "a an and about are at by during for has in is it of on or see the to through when which with".split(),
)
CITATION = re.compile(r"\b(?:fc[\s-]*\d{2,}|\d{1,4}\s+f\.?\s*r\.?\s+\d{1,5})\b", re.IGNORECASE)
WORD = re.compile(r"[a-z]+")


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def words(text: str) -> tuple[str, ...]:
    return tuple(word for word in WORD.findall(text.casefold()) if word not in STOP)


def strip_citations(text: str, aliases: tuple[str, ...]) -> tuple[str, ...]:
    """Strip the declared fictional citation forms and query-local aliases."""
    text = CITATION.sub(" ", text)
    normalized = " ".join(WORD.findall(text.casefold()))
    phrases = {" ".join(WORD.findall(alias.casefold())) for alias in aliases}
    for phrase in sorted(phrases - {""}, key=lambda s: (-len(s), s)):
        normalized = re.sub(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", normalized)
    return words(normalized)


def calendar(text: str) -> date:
    parsed = date.fromisoformat(text)
    if parsed.isoformat() != text:
        raise ValueError(f"Expected an ISO day: {text}")
    return parsed


@dataclass(frozen=True, slots=True)
class Opinion:
    id: str
    title: str
    court: str
    decision: str
    published: str | None
    topic: str
    text: str


@dataclass(frozen=True, slots=True)
class Edge:
    source: str
    target: str
    available: str | None


@dataclass(frozen=True, slots=True)
class Candidate:
    id: str
    title: str
    court: str
    decision: str
    published: str
    lexical: float
    incoming: int


@dataclass(frozen=True, slots=True)
class Reading:
    id: str
    topic: str
    text: str
    references: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Snapshot:
    hash: str
    audit_payload: bytes
    opinions: Mapping[str, Opinion]
    terms: Mapping[str, frozenset[str]]
    incoming: Mapping[str, int]
    references: Mapping[str, tuple[str, ...]]

    def candidates(self, query: tuple[str, ...]) -> tuple[Candidate, ...]:
        search = set(query)
        return tuple(
            Candidate(
                item.id, item.title, item.court, item.decision, item.published,
                len(search & self.terms[item.id]) / len(search) if search else 0.0,
                self.incoming.get(item.id, 0),
            )
            for item in self.opinions.values()
            if item.published is not None
        )

    def read(self, identifier: str) -> Reading:
        item = self.opinions[identifier]
        return Reading(item.id, item.topic, item.text, self.references.get(identifier, ()))


def load_corpus(paths: list[Path]) -> tuple[dict[str, Opinion], tuple[Edge, ...], str]:
    opinions = {}
    edges = []
    checksums = []
    for path in paths:
        raw = path.read_bytes()
        checksums.append(digest(raw))
        record = json.loads(raw)
        if record["schema"] != "gnn-precedent/corpus-v1":
            raise ValueError("Unsupported corpus schema")
        for item in map(lambda row: Opinion(**row), record["opinions"]):
            if item.id in opinions or item.court not in COURTS or item.topic not in TOPICS:
                raise ValueError(f"Invalid or duplicate opinion {item.id}")
            decision = calendar(item.decision)
            if item.published is not None and calendar(item.published) < decision:
                raise ValueError(f"Opinion {item.id} published before decision")
            opinions[item.id] = item
        edges.extend(Edge(**row) for row in record["edges"])
    seen = set()
    for edge in edges:
        pair = (edge.source, edge.target)
        if edge.source == edge.target or pair in seen or any(node not in opinions for node in pair):
            raise ValueError(f"Invalid or duplicate edge {pair}")
        seen.add(pair)
        if edge.available is not None:
            when = calendar(edge.available)
            known = [opinions[node].published for node in pair]
            if any(day is not None and calendar(day) > when for day in known):
                raise ValueError(f"Edge appeared before its published endpoint {pair}")
    return opinions, tuple(edges), digest(encode(checksums))


class SnapshotCache:
    def __init__(self) -> None:
        self.entries: dict[str, Snapshot] = {}

    def build(self, opinions: dict[str, Opinion], edges: tuple[Edge, ...], cutoff: str) -> Snapshot:
        calendar(cutoff)
        earlier = {
            key: opinions[key] for key in sorted(opinions)
            if opinions[key].published is not None and opinions[key].published < cutoff
        }
        visible = sorted(
            (
                (edge.source, edge.target, edge.available) for edge in edges
                if edge.source in earlier and edge.target in earlier
                and edge.available is not None and edge.available < cutoff
            ),
        )
        payload = encode({
            "cutoff": cutoff,
            "opinions": [
                (item.id, item.title, item.court, item.decision, item.published, item.topic, item.text)
                for item in earlier.values()
            ],
            "edges": visible,
        })
        key = digest(payload)
        if key not in self.entries:
            incoming = Counter(target for _, target, _ in visible)
            references = {
                source: tuple(target for row_source, target, _ in visible if row_source == source)
                for source in earlier
            }
            self.entries[key] = Snapshot(
                key, payload, MappingProxyType(earlier),
                MappingProxyType({key: frozenset(words(item.text)) for key, item in earlier.items()}),
                MappingProxyType(incoming), MappingProxyType(references),
            )
        return self.entries[key]
