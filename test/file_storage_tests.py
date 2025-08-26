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
    DEFAULT_STORAGE_SIZE = 100
    CUSTOM_STORAGE_SIZE = 200
    SMALL_FILE_SIZE = 10
    BIG_FILE_SIZE = 200
    def setUp(self):
        self.storage = FileStorage(size=self.DEFAULT_STORAGE_SIZE)


# Тесты для __init__
    def test_init_default_max_size(self):       # Тест только max_size с размером по умолчанию
        storage = FileStorage()
        self.assertEqual(storage._max_size, 0)

    def test_init_default_available_size(self):    #Тест только available_size с размером по умолчанию
        storage = FileStorage()
        self.assertEqual(storage._available_size, self.DEFAULT_STORAGE_SIZE)   # available_size больше max_size (100 > 0)

    def test_init_custom_max_size(self):        #Тест только max_size с кастомным размером
        storage = FileStorage(size=self.CUSTOM_STORAGE_SIZE)
        self.assertEqual(storage._max_size, self.CUSTOM_STORAGE_SIZE)

    def test_init_custom_available_size(self):       #Тест только available_size с кастомным размером
        storage = FileStorage(size=self.CUSTOM_STORAGE_SIZE)
        expected_buggy_size = self.DEFAULT_STORAGE_SIZE + self.CUSTOM_STORAGE_SIZE  # available_size = 100 + 200 = 300
        self.assertEqual(storage._available_size, expected_buggy_size)

# Тесты для write
    def test_write_success_return_value(self):                  #Проверяем возвращаемое значение
        file = MockFile("test.txt", self.SMALL_FILE_SIZE)
        result = self.storage.write(file)
        self.assertTrue(result)

    def test_write_success_file_added_to_storage(self):    #файл добавился в storage
        file = MockFile("test.txt", self.SMALL_FILE_SIZE)
        initial_count = len(self.storage._files)
        self.storage.write(file)
        self.assertEqual(len(self.storage._files), initial_count + 1)  #количество файлов увеличилось
        self.assertIn(file, self.storage._files) #файл добавлен

    def test_write_success_available_size_decreased(self):  #Уменьшение available_size после добавления
        file = MockFile("test.txt", self.SMALL_FILE_SIZE)
        initial_size = self.storage._available_size
        self.storage.write(file)
        expected_size = initial_size - self.SMALL_FILE_SIZE
        self.assertEqual(self.storage._available_size, expected_size)

    def test_write_file_too_big_return_value(self):
        file = MockFile("big.txt", self.BIG_FILE_SIZE)
        result = self.storage.write(file)
        self.assertFalse(result)

    def test_write_file_too_big_not_added_to_storage(self):     #Big файл НЕ добавился в storage
        file = MockFile("big.txt", self.BIG_FILE_SIZE)
        initial_count = len(self.storage._files)
        self.storage.write(file)
        self.assertEqual(len(self.storage._files), initial_count)    # Количество файлов не должно измениться
        self.assertNotIn(file, self.storage._files)    # Файл не должен быть в storage

    def test_write_file_too_big_available_size_unchanged(self):    #available_size НЕ изменился при неудачной записи
        file = MockFile("big.txt", self.BIG_FILE_SIZE)
        initial_size = self.storage._available_size
        self.storage.write(file)
        self.assertEqual(self.storage._available_size, initial_size)   # Размер должен остаться тем же

    def test_write_duplicate_filename(self):    #Тест записи дубликата
        file1 = MockFile("test.txt", self.SMALL_FILE_SIZE)
        file2 = MockFile("test.txt", 20)
        self.storage.write(file1)
        with self.assertRaises(FileAlreadyExistError):
            self.storage.write(file2)

# Тесты для is_exists
    def test_is_exists_true_exact_match(self):
        file = MockFile("exists.txt", self.SMALL_FILE_SIZE)
        self.storage.write(file)
        self.assertTrue(self.storage.is_exists("exists.txt"))

    def test_is_exists_false_nonexistent(self):               #Тест несуществующего файла
        self.assertFalse(self.storage.is_exists("nonexistent.txt"))

    def test_is_exists_bug_partial_filename_match(self):  # Выявление БАГа
        file = MockFile("exists.txt", self.SMALL_FILE_SIZE)
        self.storage.write(file)
        result = self.storage.is_exists("exists")
        self.assertTrue(result)          # Правильно должно быть: self.assertFalse(result)

# Тесты для get_file
    def test_get_file_exists(self):
        file = MockFile("test.txt", self.SMALL_FILE_SIZE)
        self.storage.write(file)
        result = self.storage.get_file("test.txt")
        self.assertEqual(result.get_filename(), "test.txt")
        self.assertEqual(result.get_size(), self.SMALL_FILE_SIZE)

    def test_get_file_not_exists(self):
        result = self.storage.get_file("nonexistent.txt")
        self.assertIsNone(result)

# Тесты для delete

    def test_delete_existing_file_removed_from_storage(self):   #файл удален из списка файлов
        file = MockFile("delete_me.txt", self.SMALL_FILE_SIZE)
        self.storage.write(file)
        initial_count = len(self.storage._files)
        self.storage.delete("delete_me.txt")
        self.assertEqual(len(self.storage._files), initial_count - 1)
        self.assertNotIn(file, self.storage._files)    #Файла не должно быть в списке

    def test_delete_existing_file_is_exists_returns_false(self):   #is_exists возвращает False после удаления
        file = MockFile("delete_me.txt", self.SMALL_FILE_SIZE)
        self.storage.write(file)
        self.storage.delete("delete_me.txt")
        self.assertFalse(self.storage.is_exists("delete_me.txt"))

    def test_delete_existing_file_bug_size_not_restored(self):           #vailable_size НЕ восстанавливается
        file = MockFile("delete_me.txt", self.SMALL_FILE_SIZE)
        initial_available_size = self.storage._available_size
        self.storage.write(file)                       # Записываем файл - размер уменьшается
        size_after_write = self.storage._available_size
        self.assertEqual(size_after_write, initial_available_size - self.SMALL_FILE_SIZE)
        self.storage.delete("delete_me.txt")                       # Удаляем файл
        size_after_delete = self.storage._available_size   #размер НЕ восстанавливается, остается уменьшенным
        self.assertEqual(size_after_delete, size_after_write)  #НЕПРАВИЛЬНОЕ поведение
        # Правильно должно быть: self.assertEqual(size_after_delete, initial_available_size)


if __name__ == '__main__':
    unittest.main()