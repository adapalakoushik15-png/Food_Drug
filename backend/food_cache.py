"""Read generated descriptor records on demand without changing their order or values."""
from collections.abc import Sequence
from contextlib import closing
from pathlib import Path
import pickle
import sqlite3
import threading


class FoodDescriptorCache(Sequence):
    def __init__(self, path):
        self.path = Path(path).resolve()
        self._lock = threading.Lock()
        self._connection = sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True, check_same_thread=False)
        self._connection.execute("PRAGMA cache_size=-1024")
        self._length = self._connection.execute("SELECT count(*) FROM descriptors").fetchone()[0]

    def close(self):
        with self._lock:
            self._connection.close()

    def __len__(self):
        return self._length

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self))) ]
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        with self._lock:
            row = self._connection.execute(
                "SELECT record FROM descriptors WHERE position = ?", (index,)
            ).fetchone()
        return pickle.loads(row[0])


def write_food_cache(records, path):
    """Build a sidecar from trusted local cache data, preserving exact pickle values."""
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("CREATE TABLE descriptors (position INTEGER PRIMARY KEY, record BLOB NOT NULL)")
        connection.executemany(
            "INSERT INTO descriptors VALUES (?, ?)",
            ((i, pickle.dumps(record, protocol=5)) for i, record in enumerate(records)),
        )
