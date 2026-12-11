"""Build the static Pages artifact with content-versioned CSS and JavaScript."""
import hashlib
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

ASSET_TAG = re.compile(r'<(?:link|script)\b[^>]*>', re.I)
ASSET_ATTR = re.compile(r'(?P<prefix>\b(?:href|src)\s*=\s*)(?P<quote>["\x27])(?P<url>[^"\x27]+)(?P=quote)', re.I)


def version_html(html, root):
    def tag(match):
        def attr(m):
            url = urlsplit(m['url'])
            if url.scheme or url.netloc or url.path.startswith('/') or not url.path.lower().endswith(('.css', '.js')):
                return m[0]
            path = (root / url.path).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                raise ValueError(f'Missing or invalid local asset: {url.path}')
            digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
            query = [(k, v) for k, v in parse_qsl(url.query, keep_blank_values=True) if k != 'v']
            query.append(('v', digest))
            updated = urlunsplit(('', '', url.path, urlencode(query), url.fragment))
            return m['prefix'] + m['quote'] + updated + m['quote']
        return ASSET_ATTR.sub(attr, match[0])
    return ASSET_TAG.sub(tag, html)


def build(root, output):
    output.mkdir(parents=True, exist_ok=False)
    for name in ('assets', 'docs'):
        if (root / name).is_dir():
            shutil.copytree(root / name, output / name)
    for path in root.iterdir():
        if path.is_file() and path.suffix.lower() in {'.html', '.css', '.js', '.svg', '.ico', '.png', '.jpg', '.webp', '.txt', '.json', '.xml', '.pdf'}:
            if path.suffix.lower() == '.html':
                (output / path.name).write_text(version_html(path.read_text(encoding='utf-8'), root), encoding='utf-8')
            else:
                shutil.copy2(path, output / path.name)
    (output / '.nojekyll').touch()


if __name__ == '__main__':
    build(Path(__file__).resolve().parent.parent, Path(sys.argv[1]).resolve())
