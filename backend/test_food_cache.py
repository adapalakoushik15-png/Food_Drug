import random
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from food_cache import FoodDescriptorCache, write_food_cache

class FoodCacheTests(unittest.TestCase):
    def test_sampling_order_values_and_threaded_access_match_list(self):
        records = [{"name": str(i), "moe": {"a": i / 7, "b": -i * 1.2}} for i in range(21054)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cache.sqlite"
            write_food_cache(records, path)
            cache = FoodDescriptorCache(path)
            self.assertEqual(len(cache), len(records))
            self.assertEqual(random.Random(42).sample(cache, 1500), random.Random(42).sample(records, 1500))
            self.assertEqual(cache[-1], records[-1])
            self.assertEqual(cache[:3], records[:3])
            with ThreadPoolExecutor(4) as pool:
                self.assertEqual(list(pool.map(cache.__getitem__, range(100))), records[:100])
            with self.assertRaises(IndexError):
                cache[len(cache)]
            # SQLite connections remain read-only and do not alter the artifact.
            cache.close()

if __name__ == "__main__":
    unittest.main()
