import datetime as dt, unittest
from radar import news, score as s


class T(unittest.TestCase):
    def test_windows_are_contiguous_and_end_today(self):
        w = news.windows(dt.date(2026, 12, 27))
        self.assertEqual((len(w), w[-1][1]), (7, dt.date(2026, 12, 27)))
        self.assertTrue(all(a[1] == b[0] for a, b in zip(w, w[1:])))

    def test_count_ignores_articles_outside_window(self):
        x = b"<rss><channel>" + b"".join(b"<item><pubDate>%s</pubDate></item>" % d for d in
            (b"Tue, 01 Dec 2026 08:00:00 GMT", b"Tue, 01 Sep 2026 08:00:00 GMT")) + b"</channel></rss>"
        self.assertEqual(news.count(x, dt.date(2026, 11, 1), dt.date(2026, 12, 27)), 1)

    def test_failed_source_is_none_not_zero(self):
        def bad(u): raise OSError
        self.assertEqual(news.collect({"a": "a"}, dt.date(2026, 12, 27), bad, 0)["a"], [None] * 7)

    def test_stages(self):
        for c, d, want in [([26, 0, 0, 0, 0, 0, 81], None, "Rising"), ([5, 0, 0, 0, 0, 0, 9], None, "Early"),
                           ([34, 0, 0, 0, 0, 0, 12], None, "Cooling"), ([78, 0, 0, 0, 0, 0, 81], None, "Steady"),
                           ([98, 0, 0, 0, 0, 0, 99], "down", "Cooling"), ([9] * 6 + [None], None, "No data")]:
            self.assertEqual(s.stage(c, d), want)

    def test_capped_baseline_has_no_change(self):
        self.assertIsNone(s.change([98, 0, 0, 0, 0, 0, 100]))

    def test_actions(self):
        for r, st, want in [("open", "Early", "Contact now"), ("open", "Cooling", "Contact, test small"),
                            ("unknown", "Rising", "Ask for rights"), ("unknown", "Cooling", "Skip"), ("partners", "Cooling", "Ask for rights"),
                            ("taken", "Rising", "Rights taken"), ("licence", "Rising", "Pitch a licence"),
                            ("unknown", "Peaking", "Watch"), ("closed", "Rising", "Skip")]:
            self.assertEqual(s.action(r, st), want)

    def test_missing_source_is_refused(self):
        with self.assertRaises(ValueError):
            s.score({"id": "x", "name": "x", "sources": []}, [1] * 7)

    def test_real_data_scores_and_ranks_by_region(self):
        import json
        from data.brands import B
        n = json.load(open("data/news.json"))
        rows = [s.score(b, n[b["id"]]) for b in B]
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        top = s.rank(rows, "EU")[0]
        self.assertEqual((top["actions"]["EU"], top["rights"]["EU"]), ("Contact now", "open"))
        self.assertTrue(all(set(r["rights"]) == set(s.REGIONS) for r in rows))
        by = {r["id"]: r["actions"] for r in rows}
        self.assertEqual((by["dumplings"]["US"], by["dumplings"]["ALL"]), ("Rights taken", "Ask for rights"))
        self.assertEqual(by["jellycat"]["ALL"], "Skip")
        self.assertNotIn("dumplings", [r["id"] for r in s.rank(rows, "US")[:5]])

    def test_stage_uses_unrounded_ratio(self):
        self.assertEqual(s.stage([68, 0, 0, 0, 0, 0, 100]), "Steady")
        self.assertEqual(s.stage([60, 0, 0, 0, 0, 0, 90]), "Rising")

    def test_list_covers_more_than_collectibles(self):
        from data.brands import B
        self.assertLessEqual({"Games", "Trading cards", "Building sets", "Arts, crafts and slime", "Preschool and audio"}, {b["type"] for b in B})

    def test_be_first_needs_no_known_distributor_and_no_peak(self):
        import json
        from data.brands import B
        n = json.load(open("data/news.json"))
        by = {b["id"]: s.score(b, n[b["id"]]) for b in B}
        self.assertTrue(by["dumplings"]["first"]["EU"] and by["dumplings"]["uses_partners"])
        self.assertFalse(by["dumplings"]["first"]["US"])
        self.assertFalse(by["dumplings"]["first"]["UK"])  # home market
        self.assertFalse(by["magnatiles"]["first"]["US"])  # home market
        self.assertEqual(by["boxcandiy"]["rights"]["UK"], "taken")
        for x in ("labubu", "needoh", "jellycat", "wakuku", "relatable", "onepiece"):
            self.assertFalse(by[x]["first"]["EU"], x)

    def test_page_escapes_script_closing_tag(self):
        from radar.build import embed
        self.assertNotIn("</script", embed({"n": "</script><b>"}))
