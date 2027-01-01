"""READMEのイベント表とvenues.tomlから、Journey Mapの地図を作るSphinx拡張"""

import tomllib
from datetime import date
from html import escape
from pathlib import Path

import folium
from docutils import nodes
from folium.plugins import MarkerCluster
from sphinx.util import logging

logger = logging.getLogger(__name__)

HEADER = ["event", "location", "date", "type", "lang", "title", "resource"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def parse_date(text):
    """"2026 Oct" を (2026, 10) に変換する"""
    year, month = text.split()
    return int(year), MONTHS.index(month) + 1


def get_links(entry):
    return [
        (ref.astext(), ref["refuri"])
        for ref in entry.findall(nodes.reference)
        if "refuri" in ref
    ]


def read_events(doctree):
    """README.rstを取り込んだページの表から、イベントの一覧を取り出す"""
    for table in doctree.findall(nodes.table):
        rows = [list(row.findall(nodes.entry)) for row in table.findall(nodes.row)]
        if not rows or [entry.astext() for entry in rows[0]] != HEADER:
            continue
        for row in rows[1:]:
            name, location, when, type_, _, title, _ = (
                " ".join(entry.astext().split()) for entry in row
            )
            links = get_links(row[0])
            yield {
                "name": name,
                "url": links[0][1] if links else None,
                "location": location,
                "date": when,
                "type": type_,
                "title": title,
                "resources": get_links(row[6]),
            }


def make_link(text, url):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(text)}</a>'


def make_popup(venue, events):
    """ピンをクリックしたときに表示するHTMLを作る"""
    html = [f"<h4>{escape(venue['name'])}</h4><p>{escape(events[0]['location'])}</p>"]
    for event in events:
        name = event["name"]
        name = make_link(name, event["url"]) if event["url"] else escape(name)
        type_ = f" ({escape(event['type'])})" if event["type"] else ""
        lines = [f"<b>{name}</b>", escape(event["date"]) + type_]
        if event["title"]:
            lines.append(escape(event["title"]))
        if event["resources"]:
            lines.append(" / ".join(make_link(*link) for link in event["resources"]))
        html.append(f"<p>{'<br>'.join(lines)}</p>")
    return "".join(html)


def group_by_venue(events, config, today):
    """イベントを会場ごとにまとめる。会場が未登録のイベントは警告する"""
    venue_index = {
        name: i for i, venue in enumerate(config["venues"]) for name in venue["events"]
    }
    not_attended = set(config["not_attended"])
    unused = set(venue_index) | not_attended
    groups = {}
    for event in events:
        name = event["name"]
        unused.discard(name)
        if name in not_attended:
            continue
        if name not in venue_index:
            if "online" not in event["location"].lower():
                logger.warning("journey map: venues.tomlに会場がありません: %s", name)
            continue
        if parse_date(event["date"]) < (today.year, today.month):
            groups.setdefault(venue_index[name], []).append(event)
    for name in sorted(unused):
        logger.warning("journey map: README.rstにイベントがありません: %s", name)
    return [
        (config["venues"][i], sorted(group, key=lambda e: parse_date(e["date"]), reverse=True))
        for i, group in groups.items()
    ]


def build_map(app, exception):
    if exception or app.builder.format != "html":
        return
    config = tomllib.loads(Path(app.srcdir, "venues.toml").read_text(encoding="utf-8"))
    events = read_events(app.env.get_doctree("index"))
    groups = group_by_venue(events, config, date.today())

    journey_map = folium.Map()
    # 近くのピンは件数でまとめ、拡大すると会場ごとに分かれる
    cluster = MarkerCluster(options={"maxClusterRadius": 40}).add_to(journey_map)
    for venue, venue_events in groups:
        folium.Marker(
            [venue["lat"], venue["lon"]],
            tooltip=escape(venue["name"]),
            popup=folium.Popup(make_popup(venue, venue_events), max_width=300, max_height=300),
        ).add_to(cluster)
    if groups:
        points = [(venue["lat"], venue["lon"]) for venue, _ in groups]
        journey_map.fit_bounds([[f(p[i] for p in points) for i in (0, 1)] for f in (min, max)])
    journey_map.save(Path(app.outdir, "_static", "journey-map.html"))
    logger.info(
        "journey map: %d venues, %d events", len(groups), sum(len(g) for _, g in groups)
    )


def setup(app):
    app.connect("build-finished", build_map)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
