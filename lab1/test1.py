import unittest
from unittest.mock import patch
from app import get_number


class TestInput(unittest.TestCase):

    @patch("builtins.input", return_value="5")
    def test_input(self, mock_input):
        self.assertEqual("5", get_number())
        mock_input.assert_called_once()


if __name__ == "__main__":
    unittest.main()