import time


class Cache:
    """In-memory cache with a time-to-live per entry."""

    def __init__(self, ttl=60, max_items=1000):
        self.ttl = ttl
        self.max_items = max_items
        self.data = {}

    def get(self, key):
        item = self.data.get(key)
        if item is None:
            return None
        value, stamp = item
        if time.time() - stamp > self.ttl:
            return None
        return value

    def put(self, key, value):
        if len(self.data) >= self.max_items:
            oldest = min(self.data, key=lambda k: self.data[k][1])
            del self.data[oldest]
        self.data[key] = (value, time.time())
