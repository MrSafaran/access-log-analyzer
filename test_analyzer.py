import unittest
from log_analyzer import parse_log_line


class TestLogAnalyzer(unittest.TestCase):

    def test_valid_log_line(self):
        """Test that a correctly formatted log line is parsed correctly."""
        line = '203.0.113.42 - - [01/Jun/2026:09:14:22 +0000] "GET /products/1877 HTTP/1.1" 200 5324'
        parsed = parse_log_line(line)
        
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed['ip'], '203.0.113.42')
        self.assertEqual(parsed['endpoint'], '/products/1877')
        self.assertEqual(parsed['status'], 200)

    def test_malformed_log_line(self):
        """Test that a corrupt or malformed log line returns None."""
        line = 'MALFORMED_DIRTY_LOG_LINE_12345'
        parsed = parse_log_line(line)
        
        self.assertIsNone(parsed)


if __name__ == '__main__':
    unittest.main()