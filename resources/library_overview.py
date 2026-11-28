"""Aura / Kodi 21.3: one-shot read-only local library snapshot.

Run by special://skin path, not an add-on extension. Importing for source tests
does not import Kodi. No provider, network, SQL connection, observer or cache.
"""

import json


WINDOW_ID = 11142  # Custom window 1142 plus Kodi's WINDOW_HOME offset.
PREFIX = "Aura.Library."
UNAVAILABLE = "—"
VIDEO = ("Movies", "Series", "Episodes", "MusicVideos")
AUDIO = ("Artists", "Albums", "Songs")
FIELDS = ("Total", "Watched", "Unwatched", "InProgress", "Percent")
METHODS = {
    "Movies": "VideoLibrary.GetMovies",
    "Series": "VideoLibrary.GetTVShows",
    "Episodes": "VideoLibrary.GetEpisodes",
    "MusicVideos": "VideoLibrary.GetMusicVideos",
    "Artists": "AudioLibrary.GetArtists",
    "Albums": "AudioLibrary.GetAlbums",
    "Songs": "AudioLibrary.GetSongs",
}


def rule(field, operator, value=""):
    # Kodi 21.3 List.Filter.Rule requires value even for boolean operators.
    return {"field": field, "operator": operator, "value": value}


def request(entity, metric):
    """Only vetted count methods; no sort or optional detail/art properties.

    Series exclude empty shows: Kodi's playcount rule otherwise treats empty
    shows as watched. Resume is not a third disjoint watch state.
    """
    params: dict[str, object] = {"limits": {"start": 0, "end": 1}}
    filters = []
    if entity == "Series":
        filters.append(rule("numepisodes", "greaterthan", "0"))
    if metric == "Watched":
        filters.append(rule("playcount", "greaterthan", "0"))
    elif metric == "Unwatched":
        filters.append(rule("playcount", "is", "0"))
    elif metric == "InProgress":
        filters.append(rule("inprogress", "true"))
    elif metric != "Total":
        raise ValueError("Unsupported metric")
    if entity not in VIDEO and metric != "Total":
        raise ValueError("Audio playback statistics are not part of this snapshot")
    if entity == "MusicVideos" and metric == "InProgress":
        raise ValueError("Kodi 21.3 has no music-video inprogress rule")
    if filters:
        params["filter"] = filters[0] if len(filters) == 1 else {"and": filters}
    if entity == "Artists":
        params.update(albumartistsonly=True, allroles=False)
    elif entity == "Albums":
        params["includesingles"] = False
    elif entity == "Songs":
        params.update(includesingles=True, singlesonly=False)
    return {"jsonrpc": "2.0", "id": 1, "method": METHODS[entity], "params": params}


def read_total(reply):
    """A successful explicit integer zero is data; missing/error is not zero."""
    try:
        payload = json.loads(reply)
        if "error" in payload or payload.get("id") != 1:
            return None
        total = payload["result"]["limits"]["total"]
        return total if type(total) is int and total >= 0 else None
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def reconcile(values):
    """Reject inconsistent independently observed partitions; never clamp.

    Queries are not a transaction. A resume bookmark can coexist with a positive
    playcount; never subtract InProgress from Unwatched or Total.
    """
    result = dict(values)
    total = result.get("Total")
    watched, unwatched = result.get("Watched"), result.get("Unwatched")
    if total is not None and watched is not None and unwatched is not None:
        if watched + unwatched != total:
            result["Watched"] = result["Unwatched"] = None
    for metric in ("Watched", "Unwatched", "InProgress"):
        value = result.get(metric)
        if total is not None and value is not None and value > total:
            result[metric] = None
    watched = result.get("Watched")
    result["Percent"] = ("{:.1f}%".format(100.0 * watched / total)
                         if total and watched is not None else "")
    return result


def collect(execute, active, progress):
    """At most 18 sequential local calls; stop between calls after leaving."""
    snapshot = {}
    partial = False
    for entity in VIDEO + AUDIO:
        metrics = ["Total"]
        if entity in VIDEO:
            metrics += ["Watched", "Unwatched"]
            if entity != "MusicVideos":
                metrics.append("InProgress")
        values = {}
        for metric in metrics:
            if not active():
                return None, True
            progress(entity + "." + metric)
            try:
                values[metric] = read_total(execute(json.dumps(request(entity, metric))))
            except RuntimeError:
                values[metric] = None
        values = reconcile(values)
        partial |= any(values.get(metric) is None for metric in metrics)
        snapshot[entity] = values
    return snapshot, partial


def run(window, execute, active, allowed=True):
    """Window-local busy guard; no persistent setting and no scheduled retry."""
    if not active() or window.getProperty(PREFIX + "Busy"):
        return
    window.setProperty(PREFIX + "Busy", "true")
    window.setProperty(PREFIX + "Status", "busy")
    try:
        for entity in VIDEO + AUDIO:
            for metric in FIELDS:
                window.setProperty(PREFIX + entity + "." + metric,
                                   "" if metric == "Percent" else UNAVAILABLE)
        # Video SQL totals precede per-item source-lock checks. Never disclose
        # those aggregates in a locked, non-master session.
        if not allowed:
            window.setProperty(PREFIX + "Status", "restricted")
            return
        snapshot, partial = collect(
            execute, active, lambda value: window.setProperty(PREFIX + "Progress", value))
        if snapshot is None or not active():
            window.setProperty(PREFIX + "Status", "interrupted")
            return
        for entity, values in snapshot.items():
            for metric, value in values.items():
                window.setProperty(PREFIX + entity + "." + metric,
                                   UNAVAILABLE if value is None else str(value))
        window.setProperty(PREFIX + "Status", "partial" if partial else "ready")
    finally:
        window.clearProperty(PREFIX + "Progress")
        window.clearProperty(PREFIX + "Busy")


if __name__ == "__main__":
    import xbmc
    import xbmcgui

    run(xbmcgui.Window(WINDOW_ID), xbmc.executeJSONRPC,
        lambda: xbmcgui.getCurrentWindowId() == WINDOW_ID,
        allowed=not xbmc.getCondVisibility("System.HasLocks")
        or xbmc.getCondVisibility("System.IsMaster"))
