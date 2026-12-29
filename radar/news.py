"""Count dated Google News articles per brand in equal windows. Counts cap at 100."""
import datetime as dt, email.utils, json, os, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

CAP, DAYS, WINDOWS = 100, 60, 7


def windows(today, days=DAYS, n=WINDOWS):
    """Oldest first; each is (start, end) with end exclusive."""
    return [(today - dt.timedelta(days * (i + 1)), today - dt.timedelta(days * i)) for i in reversed(range(n))]


def count(xml, start, end):
    """Articles whose own date falls inside the window (the feed is not trusted to filter)."""
    n = 0
    for item in ET.fromstring(xml).iter("item"):
        d = email.utils.parsedate_to_datetime(item.findtext("pubDate")).date()
        n += start <= d < end
    return n


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "toy-radar/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def collect(queries, today, fetch=fetch, pause=0.4):
    def one(job):
        bid, q, (s, e) = job
        full = f"{q} after:{s} before:{e}"
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": full, "hl": "en-GB", "gl": "GB", "ceid": "GB:en"})
        for k in range(2):
            try:
                time.sleep(pause)
                return bid, count(fetch(url), s, e)
            except Exception:
                time.sleep(pause * 4)
        return bid, None
    jobs = [(b, q, w) for b, q in queries.items() for w in windows(today)]
    out = {b: [] for b in queries}
    with ThreadPoolExecutor(6) as ex:
        for bid, n in ex.map(one, jobs):
            out[bid].append(n)
    return out
