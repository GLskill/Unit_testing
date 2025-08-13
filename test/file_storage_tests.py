import unittest
from file_storage import FileStorage
from file_already_exist_error import FileAlreadyExistError


class MockFile:      # mock-класс для тестов
    def __init__(self, filename, size):
        self.filename = filename
        self.size = size

    def get_filename(self):
        return self.filename

    def get_size(self):
        return self.size


class TestFileStorage(unittest.TestCase):

    def setUp(self):                            # Создание FileStorage перед тестом
        self.storage = FileStorage(size=100)

# Тесты для __init__
    def test_init_default_size(self):           # Тест с размером по умолчанию
        storage = FileStorage()
        self.assertEqual(storage._max_size, 0)
        self.assertEqual(storage._available_size, 100)

    def test_init_custom_size(self):        # Тест с кастомным размером
        storage = FileStorage(size=200)
        self.assertEqual(storage._max_size, 200)
        self.assertEqual(storage._available_size, 300)    # 100 + 200

# Тесты для write
    def test_write_success(self):                     # Тест успешной записи
        file = MockFile("test.txt", 10)
        result = self.storage.write(file)
        self.assertTrue(result)

    def test_write_file_too_big(self):                 # Тест записи файла большого размера
        file = MockFile("big.txt", 200)
        result = self.storage.write(file)
        self.assertFalse(result)

    def test_write_duplicate_filename(self):    # Тест записи дубликата
        file1 = MockFile("test.txt", 10)
        file2 = MockFile("test.txt", 20)
        self.storage.write(file1)
        with self.assertRaises(FileAlreadyExistError):
            self.storage.write(file2)

# Тесты для is_exists
    def test_is_exists_true(self):                          # тест существующего файла
        file = MockFile("exists.txt", 10)
        self.storage.write(file)
        self.assertTrue(self.storage.is_exists("exists.txt"))

    def test_is_exists_false(self):                                  # Тест несуществующего файла
        self.assertFalse(self.storage.is_exists("nonexistent.txt"))

# Тесты для get_file
    def test_get_file_exists(self):                     # Тест получения существующего файла
        file = MockFile("test.txt", 10)
        self.storage.write(file)
        result = self.storage.get_file("test.txt")
        self.assertEqual(result.get_filename(), "test.txt")

    def test_get_file_not_exists(self):                    # Тест получения несуществующего файла
        result = self.storage.get_file("nonexistent.txt")
        self.assertIsNone(result)

# Тесты для delete
    def test_delete_existing_file(self):                          #Тест удаления существующего файла
        file = MockFile("delete_me.txt", 10)
        self.storage.write(file)
        self.storage.delete("delete_me.txt")
        self.assertFalse(self.storage.is_exists("delete_me.txt"))

    def test_delete_nonexistent_file(self):                     # Тест удаления несуществующего файла
        with self.assertRaises((ValueError, AttributeError)):
            self.storage.delete("nonexistent.txt")


if __name__ == '__main__':
    unittest.main()