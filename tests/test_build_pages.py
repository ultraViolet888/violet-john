import hashlib
import tempfile
import unittest
from pathlib import Path
from tools.build_pages import version_html, build


class AssetVersions(unittest.TestCase):
    def test_versions_change_only_with_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            css = root / 'style.css'
            css.write_text('a{}')
            (root / 'script.js').write_text('let x=1;')
            html = '<link href="style.css"><script src="script.js"></script><script src="https://example.com/x.js"></script>'
            first = version_html(html, root)
            self.assertIn('style.css?v=' + hashlib.sha256(css.read_bytes()).hexdigest()[:16], first)
            self.assertEqual(first, version_html(first, root))
            css.write_text('b{}')
            second = version_html(html, root)
            self.assertNotEqual(first, second)
            self.assertEqual(first.split('<script')[1:], second.split('<script')[1:])
            self.assertIn('https://example.com/x.js', second)

    def test_missing_asset_fails_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                version_html('<script src="missing.js"></script>', Path(tmp))

    def test_build_keeps_source_and_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'assets').mkdir()
            (root / 'assets' / 'photo.jpg').write_bytes(b'photo')
            (root / 'style.css').write_text('a{}')
            html = '<link href="style.css">'
            (root / 'index.html').write_text(html)
            output = root / 'out'
            build(root, output)
            self.assertEqual((root / 'index.html').read_text(), html)
            self.assertIn('?v=', (output / 'index.html').read_text())
            self.assertEqual((output / 'assets' / 'photo.jpg').read_bytes(), b'photo')
            self.assertTrue((output / '.nojekyll').exists())
