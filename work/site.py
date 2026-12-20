"""Make a Git-friendly index with local JPEG links from the offline package."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = b'<script id="photos" type="application/json">'
PREFIX = b'data:image/jpeg;base64,'


def build_site(offline, root):
    before, tail = offline.split(TAG)
    data, after = tail.split(b'</script>', 1)
    photos = json.loads(data)
    assert set(photos) == {str(i) for i in range(1, 58)}
    for key, encoded in photos.items():
        file = f'plate{key}.jpg'
        if base64.b64decode(encoded, validate=True) != (root / 'work' / file).read_bytes():
            raise ValueError(f'Gallery image differs from the offline build: {file}')
        photos[key] = file
    page = before + TAG + json.dumps(photos, separators=(',', ':')).encode() + b'</script>' + after
    if page.count(PREFIX) != 3:
        raise ValueError('Check gallery URL construction in the bundled viewer')
    (root / 'index.html').write_bytes(page.replace(PREFIX, b'work/'))


if __name__ == '__main__':
    build_site((ROOT / 'outputs' / '五山校园沙盘.html').read_bytes(), ROOT)
