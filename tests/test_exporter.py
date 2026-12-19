import unittest

from exporter.exporter import probe, render


class ExporterTests(unittest.TestCase):
    def test_render_up_and_down(self):
        text = render([
            ({"name": "r1", "type": "tcp"}, True, 0.5),
            ({"name": "r2", "type": "ping"}, False, 3),
        ])
        self.assertIn('target_up{name="r1",type="tcp"} 1', text)
        self.assertIn('target_up{name="r2",type="ping"} 0', text)

    def test_render_escapes_quotes(self):
        text = render([({"name": 'a"b', "type": "tcp"}, True, 0)])
        self.assertIn('name="a\\"b"', text)

    def test_unknown_type(self):
        with self.assertRaises(ValueError):
            probe({"name": "x", "type": "smtp", "host": "x"})


if __name__ == "__main__":
    unittest.main()
