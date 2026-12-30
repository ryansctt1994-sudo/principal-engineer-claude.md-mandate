from unittest import TestCase
from check_shape import shape,scan
class Tests(TestCase):
    def test_all_cards(self):
        r=scan()
        self.assertEqual(len(r),11)
        self.assertTrue(all(r.values()))
    def test_negative_controls(self):
        self.assertFalse(shape("---\nname: other\ndescription: use\n---\nbody","x"))
        self.assertFalse(shape("---\nname: x\n---\nbody","x"))
        self.assertFalse(shape("---\nname: x\ndescription: use\n---\n","x"))
    def test_minimum(self):
        self.assertTrue(shape("---\nname: x\ndescription: use\n---\nbody","x"))
