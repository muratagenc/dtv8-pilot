import json
import os
import threading

from .cache import Cache


class Store:
    """Key-value store persisted to one JSON file, with a read cache."""

    def __init__(self, path, ttl=60):
        self.path = path
        self.cache = Cache(ttl=ttl)
        self.lock = threading.Lock()
        self.data = {}
        if os.path.exists(path):
            with open(path) as f:
                self.data = json.load(f)

    def get(self, key):
        v = self.cache.get(key)
        if v is not None:
            return v
        v = self.data.get(key)
        if v is not None:
            self.cache.put(key, v)
        return v

    def set(self, key, value):
        self.data[key] = value
        self.cache.put(key, value)
        with open(self.path, "w") as f:
            json.dump(self.data, f)

    def delete(self, key):
        with self.lock:
            self.data.pop(key, None)
            with open(self.path, "w") as f:
                json.dump(self.data, f)
