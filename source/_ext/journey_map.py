"""READMEのイベント表とvenues.csvから、Journey Mapの地図を作るSphinx拡張

venues.csvの書き方:

* 1行 = 1イベント。古い順に並べ、新しいイベントは末尾に追加する
* eventにはREADME.rstのevent列と同じ名前を書く
* 同じ会場のイベントは1本のピンにまとめる
* latとlonが空欄なら、それより上の行にある同じ会場の座標を使う
* 会場が移転したら、新しい座標を書く。以降の行は新しい座標を使う
* 参加していないイベントは、venueを空欄にする
* locationがOnlineを含むイベントは、現地で参加した場合だけ書く
"""

import csv
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path

import folium
from docutils import nodes
from folium.plugins import MarkerCluster
from jinja2 import Template
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

HEADER = ["event", "location", "date", "type", "lang", "title", "resource"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

# ピンをクリックしたときに表示する内容
POPUP_TEMPLATE = Template(
    """
{% macro link(text, url) %}<a href="{{ url }}" target="_blank" rel="noopener">{{ text }}</a>{% endmacro %}
<h4>{{ venue.name }}</h4>
<p>{{ events[0].location }}</p>
{% for event in events %}
<p>
  <b>{% if event.url %}{{ link(event.name, event.url) }}{% else %}{{ event.name }}{% endif %}</b><br>
  {{ event.date }}{% if event.type %} ({{ event.type }}){% endif %}<br>
  {% if event.title %}{{ event.title }}<br>{% endif %}
  {% for text, url in event.resources %}
  {{ link(text, url) }}{{ " / " if not loop.last }}
  {% endfor %}
</p>
{% endfor %}
""",
    autoescape=True,
)


@dataclass
class Event:
    """READMEのイベント表の1行"""

    name: str  # "PyCon JP 2025"
    url: str | None  # "https://2025.pycon.jp/" (リンクがなければNone)
    location: str  # "Hiroshima, Japan"
    date: str  # "2025 Sep"
    type: str  # "Talk", "LT", "Poster", "Panel" (空の場合もある)
    title: str  # "Python開発環境の整え方ライブデモ" (空の場合もある)
    resources: list[tuple[str, str]]  # [("Slides", "https://..."), ("Video", "https://...")]

    @property
    def parsed_date(self) -> tuple[int, int]:
        """dateを比較できる形にする。"2025 Sep" なら (2025, 9)"""
        year, month = self.date.split()
        return int(year), MONTHS.index(month) + 1


@dataclass(frozen=True)
class Venue:
    """地図にピンを立てる会場。辞書のキーにするのでfrozenにする"""

    name: str  # "広島国際会議場"
    lat: float  # 34.39207
    lon: float  # 132.45104


def get_links(entry: nodes.entry) -> list[tuple[str, str]]:
    """表のセルに含まれるリンクを、(テキスト, URL)のリストで返す"""
    return [
        (ref.astext(), ref["refuri"])
        for ref in entry.findall(nodes.reference)
        if "refuri" in ref
    ]


def read_events(doctree: nodes.document) -> Iterator[Event]:
    """README.rstを取り込んだページの表から、イベントを1件ずつ取り出す

    yieldする値の例:

        Event(
            name="PyCon JP 2025",
            url="https://2025.pycon.jp/",
            location="Hiroshima, Japan",
            date="2025 Sep",
            type="Talk",
            title="Python開発環境の整え方ライブデモ",
            resources=[
                ("Slides", "https://docs.google.com/presentation/..."),
                ("Video", "https://www.youtube.com/watch?v=..."),
            ],
        )
    """
    for table in doctree.findall(nodes.table):
        rows = [list(row.findall(nodes.entry)) for row in table.findall(nodes.row)]
        if not rows or [entry.astext() for entry in rows[0]] != HEADER:
            continue
        for row in rows[1:]:
            name, location, when, type_, _, title, _ = (entry.astext() for entry in row)
            links = get_links(row[0])
            yield Event(
                name=name,
                url=links[0][1] if links else None,
                location=location,
                date=when,
                type=type_,
                title=title,
                resources=get_links(row[6]),
            )


def read_venues(path: Path) -> dict[str, Venue | None]:
    """venues.csvを読み、イベント名をキー、会場を値とする辞書を返す

    不参加か、座標がわからなければ、値はNone。

    戻り値の例:

        {
            "PyCon JP 2022": Venue("TOC有明", 35.63246, 139.78838),
            "PyCon APAC 2023": Venue("TOC有明", 35.63246, 139.78838),
            "PyCon US 2022": None,
        }
    """
    venues = {}
    latest = {}  # 会場名ごとの、いちばん新しい座標
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            event, name, lat, lon = (
                row[key].strip() for key in ("event", "venue", "lat", "lon")
            )
            if not name:
                venues[event] = None
                continue
            if lat and lon:
                latest[name] = (float(lat), float(lon))
            elif lat or lon:
                logger.warning("journey map: latとlonの片方が空欄です: %s", event)
            if name not in latest:
                logger.warning("journey map: 会場の座標がありません: %s (%s)", name, event)
                venues[event] = None
                continue
            venues[event] = Venue(name, *latest[name])
    return venues


def group_by_venue(
    events: Iterable[Event], venues: dict[str, Venue | None], today: date
) -> dict[Venue, list[Event]]:
    """イベントを会場ごとにまとめる。会場が未登録のイベントは警告する

    会場をキー、そこで開催されたイベントのリスト(新しい順)を値とする辞書を返す。

    戻り値の例:

        {
            Venue("TOC有明", 35.63246, 139.78838): [
                Event(name="PyCon JP 2024", date="2024 Sep", ...),
                Event(name="PyCon APAC 2023", date="2023 Oct", ...),
                Event(name="PyCon JP 2022", date="2022 Oct", ...),
            ],
            Venue("広島国際会議場", 34.39207, 132.45104): [
                Event(name="PyCon JP 2025", date="2025 Sep", ...),
            ],
        }
    """
    unmatched_names = set(venues)  # READMEでまだ見つかっていない、CSVのイベント名
    groups = {}
    for event in events:
        name = event.name
        unmatched_names.discard(name)
        if name not in venues:
            if "online" not in event.location.lower():
                logger.warning("journey map: venues.csvに会場がありません: %s", name)
            continue
        venue = venues[name]
        if venue and event.parsed_date < (today.year, today.month):
            groups.setdefault(venue, []).append(event)
    for name in sorted(unmatched_names):
        logger.warning("journey map: README.rstにイベントがありません: %s", name)
    for group in groups.values():
        group.sort(key=lambda event: event.parsed_date, reverse=True)
    return groups


def build_map(app: Sphinx, exception: Exception | None) -> None:
    """ビルドの最後に呼ばれ、地図を_static/journey-map.htmlに保存する"""
    if exception or app.builder.format != "html":
        return
    venues = read_venues(Path(app.srcdir, "venues.csv"))
    events = read_events(app.env.get_doctree("index"))
    groups = group_by_venue(events, venues, date.today())

    journey_map = folium.Map()
    # 近くのピンは件数でまとめ、拡大すると会場ごとに分かれる
    cluster = MarkerCluster(options={"maxClusterRadius": 40}).add_to(journey_map)
    for venue, venue_events in groups.items():
        popup = POPUP_TEMPLATE.render(venue=venue, events=venue_events)
        folium.Marker(
            [venue.lat, venue.lon],
            tooltip=escape(venue.name),
            popup=folium.Popup(popup, max_width=300, max_height=300),
        ).add_to(cluster)
    # すべてのピンが収まる範囲を最初に表示する
    journey_map.fit_bounds(cluster.get_bounds())
    journey_map.save(Path(app.outdir, "_static", "journey-map.html"))
    logger.info(
        "journey map: %d venues, %d events", len(groups), sum(map(len, groups.values()))
    )


def setup(app: Sphinx) -> dict[str, bool]:
    """Sphinx拡張として登録する"""
    app.connect("build-finished", build_map)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
