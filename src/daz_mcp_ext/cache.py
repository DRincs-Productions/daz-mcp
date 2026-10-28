"""Content-addressed local analysis cache; no scene mutations."""
import hashlib
import json
import os
import tempfile
from pathlib import Path


class AnalysisCache:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def key(self, image: Path, model: str, version: str, parameters: dict) -> str:
        digest = hashlib.sha256(Path(image).read_bytes()).hexdigest()
        payload = json.dumps([digest, model, version, parameters], sort_keys=True,
                             separators=(',', ':'), allow_nan=False)
        return hashlib.sha256(payload.encode()).hexdigest()

    def _path(self, key: str) -> Path:
        if len(key) != 64 or any(c not in '0123456789abcdef' for c in key):
            raise ValueError('Invalid cache key')
        return self.root / (key + '.json')

    def get(self, key: str):
        try:
            record = json.loads(self._path(key).read_text(encoding='utf-8'))
            if record['schema'] != 1 or record['key'] != key:
                return None
            return record['result']
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def put(self, key: str, result):
        target = self._path(key)
        payload = json.dumps({'schema': 1, 'key': key, 'result': result}, allow_nan=False)
        fd, temporary = tempfile.mkstemp(dir=self.root, suffix='.tmp')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
