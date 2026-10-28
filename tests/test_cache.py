import tempfile
import unittest
from pathlib import Path
from daz_mcp_ext.cache import AnalysisCache


class CacheTests(unittest.TestCase):
    def test_invalidation_and_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / 'reference.bin'
            image.write_bytes(b'first')
            cache = AnalysisCache(root / 'cache')
            key = cache.key(image, 'pose', '1', {'resolution': 512})
            cache.put(key, {'joints': []})
            self.assertEqual(cache.get(key), {'joints': []})
            image.write_bytes(b'changed')
            self.assertNotEqual(key, cache.key(image, 'pose', '1', {'resolution': 512}))
            self.assertNotEqual(key, cache.key(image, 'pose', '2', {'resolution': 512}))
            cache._path(key).write_text('{broken')
            self.assertIsNone(cache.get(key))
            with self.assertRaises(ValueError):
                cache.put('../escape', {})
