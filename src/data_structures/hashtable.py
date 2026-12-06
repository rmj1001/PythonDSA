import doctest
import unittest as ut
from collections.abc import Hashable, Iterator, Iterable

type KeyValue[K: Hashable, V] = tuple[K, V]
type HashBucket[K: Hashable, V] = list[KeyValue[K, V]]
type HashList[K: Hashable, V] = list[HashBucket[K, V]]
MISSING = sentinel("MISSING")


class HashTableError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)


class HashTable[K: Hashable, V]:
    def __init__(self, starting_data: Iterable[KeyValue[K, V]] | None = None, capacity: int = 100):
        if capacity <= 0:
            raise HashTableError(f"Capacity {capacity} is invalid. Must be greater than 0.")

        self.capacity: int = capacity
        self.table: HashList[K, V] = [[] for _ in range(self.capacity)]
        self._count: int = 0

        if starting_data is not None:
            for k, v in starting_data:
                self[k] = v

    def __eq__(self, other: object, /) -> bool:
        """
        Check if two HashTable objects are equal

        >>> HashTable() == HashTable()
        True

        :param other: Other HashTable object
        :return: True if equal, False otherwise
        """
        if not isinstance(other, HashTable):
            return NotImplemented

        if len(self) != len(other):
            return False

        for k, v in self.items():
            if k not in other or other[k] != v:
                return False

        return True

    def __repr__(self) -> str:
        """
        Create a string representation of the HashTable

        >>> blank = HashTable()
        >>> print(blank)
        HashTable{}
        """
        if len(self) == 0:
            return 'HashTable{}'

        kvpairs: list[str] = []

        for container in self.table:
            for k, v in container:
                kvpairs.append(f'\t{k}: {v}')

        out = 'HashTable\n{\n' + '\n'.join(kvpairs) + '\n}'

        return out

    def __getitem__(self, key: K) -> V:
        """
        Alias for HashTable.get(key)

        >>> table = HashTable()
        >>> table[1] = 1
        >>> print(table[1])
        1

        :param key: HashTable key
        :return: Value, or raise HashTableError if key doesn't exist
        """
        value: V = self.get(key, MISSING)

        if value is MISSING:
            raise KeyError(key)

        return value

    def __setitem__(self, key: K, value: V) -> None:
        """
        Alias for HashTable.set(key, value)

        >>> table = HashTable()
        >>> table[1] = 1
        >>> print(table[1])
        1

        :param key: HashTable key
        :param value: Value to set
        """
        self.set(key, value)

    def __delitem__(self, key: K) -> None:
        """
        Alias for HashTable.remove(key)

        >>> table = HashTable()
        >>> table[1] = 1
        >>> del table[1]
        >>> 1 in table
        False

        :param key: HashTable key
        """
        self.remove(key)

    def __contains__(self, key: object) -> bool:
        """
        Check if a key exists in the HashTable

        >>> table = HashTable()
        >>> table[1] = 1
        >>> 1 in table
        True

        >>> 2 in table
        False

        :param key: HashTable key
        :return: True if key exists, False otherwise
        """
        if not isinstance(key, Hashable):
            raise TypeError(key)

        value: V = self.get(key, MISSING)

        return value is not MISSING

    def __len__(self) -> int:
        """
        Get the number of key/value pairs in the HashTable

        >>> table = HashTable()
        >>> print(len(table))
        0

        >>> table[1] = 1
        >>> print(len(table))
        1

        :return: Number of key/value pairs
        """
        return self._count

    def __iter__(self) -> Iterator[K]:
        """
        Iterate over the keys in the HashTable

        >>> table = HashTable()
        >>> table['Roy'] = 0
        >>> table['Sasha'] = 1
        >>> names = list(table)
        >>> names.sort()
        >>> print(names)
        ['Roy', 'Sasha']

        :return: Iterator
        """
        for container in self.table:
            for k, _ in container:
                yield k

    def _try_resize(self) -> None:
        """
        Extend the capacity of the table if the load factor
        exceeds 75%

        >>> table = HashTable(capacity=10)
        >>> print(table.capacity)
        10

        >>> for i in range(10):
        ...     table[i] = i
        ...
        >>> print(table.capacity)
        20

        """
        if self._load_factor() > 0.75:
            old_items = list(self.items())
            self.capacity *= 2
            self.table = [[] for _ in range(self.capacity)]
            self._count = 0

            for k, v in old_items:
                self[k] = v

    def _load_factor(self) -> float:
        """
        Determine the load factor for the table (# keys / # buckets)

        >>> table = HashTable(capacity=10)
        >>> print(table._load_factor())
        0.0

        >>> for i in range(6):
        ...     table[i] = i
        ...
        >>> print(table._load_factor())
        0.6

        :return: Load factor
        """
        return self._count / self.capacity

    def _hash(self, key: K) -> int:
        """
        Get an integer representation of the key from 0 - HashTable.size

        >>> table = HashTable(capacity=10)
        >>> table._hash('Roy') == hash('Roy') % table.capacity
        True

        :param key: The key to hash
        :return: int
        """
        return hash(key) % self.capacity

    def _get_bucket(self, key: K) -> HashBucket[K, V]:
        """
        Get the HashBucket[K, V] of the key

        >>> table = HashTable(capacity=10)
        >>> bucket = table._get_bucket('Roy')
        >>> isinstance(bucket, list)
        True

        :param key: HashTable key
        :return: HashBucket[K, V]
        """
        index = self._hash(key)
        return self.table[index]

    def set(self, key: K, value: V) -> None:
        """
        Set a key to a value, or update the value if the key exists

        >>> table = HashTable()
        >>> table.set('Roy', 1)
        >>> table['Roy']
        1

        :param key: HashTable key
        :param value: Value to set
        """
        container: HashBucket[K, V] = self._get_bucket(key)

        for i, (k, v) in enumerate(container):
            if k == key:
                container[i] = (k, value)
                return

        container.append((key, value))
        self._count += 1
        self._try_resize()

    def get[T = None](self, key: K, default: T = None) -> V:
        """
        Get a value from the HashTable key. If key doesn't exist, return default
        if a default value was provided.

        >>> table = HashTable()
        >>> table.set('Roy', 1)
        >>> table.get('Roy')
        1

        >>> table.get('Sasha', -1)
        -1

        :param key: HashTable key
        :param default: Default value to return if key doesn't exist
        :return: Value or default if key doesn't exist
        """
        container: HashBucket[K, V] = self._get_bucket(key)

        for k, v in container:
            if k == key:
                return v

        return default

    def remove(self, key: K) -> None:
        """
        Remove a key/value pair from the Hashmap based on the key.
        If the key doesn't exist, raise HashTableError.

        >>> table = HashTable()
        >>> table.set('Roy', 1)
        >>> table.remove('Roy')

        >>> table.remove('Sasha')
        Traceback (most recent call last):
        ...
        KeyError: 'Sasha'

        :param key: HashTable key
        """
        container: HashBucket[K, V] = self._get_bucket(key)

        for i, (k, v) in enumerate(container):
            if k == key:
                del container[i]
                self._count -= 1
                return

        raise KeyError(key)

    def items(self) -> Iterator[KeyValue[K, V]]:
        """
        Iterate over all key/value pairs in the HashTable

        >>> table = HashTable()
        >>> table['Roy'] = 1
        >>> table['Sasha'] = 2
        >>> items = [item for item in table.items()]
        >>> items.sort()

        >>> for name, number in items:
        ...     print(name, number)
        ...
        Roy 1
        Sasha 2

        :return: Iterator containing all key/value pairs
        """
        for container in self.table:
            for k, v in container:
                yield k, v

    def keys(self) -> Iterator[K]:
        """
        Iterate over all keys in the HashTable

        >>> table = HashTable()
        >>> table['Roy'] = 1
        >>> table['Sasha'] = 2
        >>> keys = [item for item in table.keys()]
        >>> keys.sort()

        >>> for name in keys:
        ...     print(name)
        ...
        Roy
        Sasha

        :return: Iterator containing all keys
        """
        return iter(self)

    def values(self) -> Iterator[V]:
        """
        Iterate over all values in the HashTable

        >>> table = HashTable()
        >>> table['Roy'] = 1
        >>> table['Sasha'] = 2
        >>> values = [item for item in table.values()]
        >>> values.sort()

        >>> for number in values:
        ...     print(number)
        ...
        1
        2

        :return: Iterator containing all values
        """
        for container in self.table:
            for _, v in container:
                yield v


class TestHashTable(ut.TestCase):
    def test_init(self):
        table = HashTable()

        self.assertIsInstance(table, HashTable)

    def test_set(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)
        table['Troy'] = 4

        self.assertTrue('Alice' in table)
        self.assertTrue('Bob' in table)
        self.assertTrue('Charlie' in table)
        self.assertTrue('Troy' in table)

    def test_get(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)

        self.assertEqual(table.get('Alice'), 1)
        self.assertEqual(table.get('Bob'), 2)
        self.assertEqual(table['Charlie'], 3)

    def test_remove(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)

        table.remove('Alice')
        del table['Bob']

        self.assertFalse('Alice' in table)
        self.assertFalse('Bob' in table)
        self.assertTrue('Charlie' in table)

    def test_keys(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)

        keys: list[str] = list(table.keys())
        keys.sort()

        self.assertEqual(keys, ['Alice', 'Bob', 'Charlie'])

    def test_values(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)

        values: list[str] = list(table.values())
        values.sort()

        self.assertEqual(values, [1, 2, 3])

    def test_items(self):
        table = HashTable()
        table.set('Alice', 1)
        table.set('Bob', 2)
        table.set('Charlie', 3)

        items: list[tuple[str, int]] = list(table.items())
        items.sort()

        self.assertEqual(items, [('Alice', 1), ('Bob', 2), ('Charlie', 3)])


if __name__ == '__main__':
    r = doctest.testmod()
    print(f'Doctests: {'Success' if r.failed == 0 else 'Failure'}')
    ut.main()
