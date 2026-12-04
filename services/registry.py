"""In-memory storage using a dictionary (Task 3)."""


class Registry:
    """Keeps many objects in memory, keyed by id.

    A dictionary gives O(1) lookup by id; lists are used for results that need
    an order (search and display).
    """

    def __init__(self, name="items"):
        self.name = name
        self._items = {}
        self._next_id = 1

    def add(self, item):
        if item.id is None:
            while self._next_id in self._items:
                self._next_id += 1
            item.id = self._next_id
        if item.id in self._items:
            raise KeyError(f"{self.name}: id {item.id} already exists.")
        self._items[item.id] = item
        return item

    def update(self, item):
        if item.id not in self._items:
            raise KeyError(f"{self.name}: id {item.id} not found.")
        self._items[item.id] = item
        return item

    def delete(self, item_id):
        if item_id not in self._items:
            raise KeyError(f"{self.name}: id {item_id} not found.")
        return self._items.pop(item_id)

    def get(self, item_id):
        return self._items.get(item_id)

    def all(self) -> list:
        return [self._items[k] for k in sorted(self._items)]

    def search(self, text: str) -> list:
        text = text.lower().strip()
        if not text:
            return self.all()
        results = []
        for item in self.all():
            haystack = str(item) + " " + " ".join(str(v) for v in item.to_dict().values())
            if text in haystack.lower():
                results.append(item)
        return results

    def display(self) -> str:
        if not self._items:
            return f"No {self.name} recorded."
        lines = [f"{self.name} ({len(self)}):"]
        lines += [f"  {item}" for item in self.all()]
        return "\n".join(lines)

    def clear(self):
        self._items.clear()
        self._next_id = 1

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        return iter(self.all())

    def __contains__(self, item_id):
        return item_id in self._items
