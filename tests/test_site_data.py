"""Run without site regeneration or model inference."""
import math
import unittest

from build import check_site_data, read_site_data


class SiteData(unittest.TestCase):
    def test_roundoff_and_field_order(self):
        check_site_data({"x": [0.125, 0.0], "n": 1},
                        {"n": 1, "x": [math.nextafter(0.125, 1), 1e-13]})

    def test_substantive_differences(self):
        for a, b in [(1, True), (1, 1.0), (10**13, 10**13+1), (0.1, 0.10001),
                     ([1], [1, 2]), ([1, 2], [2, 1]), ("A", "a"), ({"a":1}, {"b":1}),
                     (1.0, math.inf), (1.0, math.nan)]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                check_site_data(a, b)

    def test_envelope(self):
        self.assertEqual(read_site_data('const lab = {"a":1};\n'), {"a":1})
        for raw in ['{};', 'const lab = {}; more();', 'const lab = {"x":0,"x":0};',
                    'const lab = {"x":NaN};', 'const lab = {}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                read_site_data(raw)
