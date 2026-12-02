import unittest
from <package>.factories import create_some_filter
class TestSomeFilter(unittest.TestCase):
    
    def test_filters_correctly(self):
        f = create_some_filter(10)
        self.assertEqual(..., ...)
        
    def test_empty_input(self):
        self.assertEqual(create_some_filter(10)([]), [])