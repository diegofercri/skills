import contextlib
import io
from pathlib import Path
import runpy
import types
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills' / 'ui-quality' / 'scripts' / 'contrast.py'
# run_path compiles without writing bytecode into the skill folder, which is installed as is.
contrast = types.SimpleNamespace(**runpy.run_path(str(SCRIPT)))


class ContrastTests(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = contrast.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_known_ratios(self):
        self.assertAlmostEqual(contrast.ratio('#000000', '#ffffff'), 21.0, places=6)
        self.assertAlmostEqual(contrast.ratio('#fff', '#000'), 21.0, places=6)
        self.assertAlmostEqual(contrast.ratio('#777777', '#ffffff'), 4.478, places=3)
        self.assertAlmostEqual(contrast.ratio('767676', 'FFFFFF'), 4.542, places=3)
        self.assertAlmostEqual(contrast.ratio('#abcdef', '#abcdef'), 1.0, places=6)

    def test_order_of_colors_does_not_matter(self):
        self.assertEqual(contrast.ratio('#336699', '#f0f0f0'), contrast.ratio('#f0f0f0', '#336699'))

    def test_thresholds_use_the_unrounded_ratio(self):
        code, out, _ = self.run_cli('#777777', '#ffffff')
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ['4.478:1', 'text (4.5:1): fail', 'large text (3:1): pass', 'non-text (3:1): pass'])
        self.assertEqual(contrast.report(4.4999).splitlines()[:2], ['4.499:1', 'text (4.5:1): fail'])

    def test_invalid_input_is_rejected(self):
        for args in (('#12345', '#fff'), ('#ggg', '#fff'), ('#fff',)):
            code, out, err = self.run_cli(*args)
            self.assertEqual(code, 2)
            self.assertEqual(out, '')
            self.assertTrue(err)


if __name__ == '__main__':
    unittest.main()
