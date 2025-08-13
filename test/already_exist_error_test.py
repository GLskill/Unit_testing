import unittest

from file_already_exist_error import FileAlreadyExistError


class TestFileAlreadyExistError(unittest.TestCase):

    def test_file_already_exists(self):
        message = "File already exists"
        error = FileAlreadyExistError(message)
        self.assertEqual(str(error), message)


if __name__ == '__main__':
    unittest.main()