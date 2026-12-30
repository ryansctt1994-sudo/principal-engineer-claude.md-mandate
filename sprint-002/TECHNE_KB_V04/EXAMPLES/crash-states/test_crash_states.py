import unittest
from crash_states import NEW, OLD, WAYS, Disk, check
class Tests(unittest.TestCase):
    def test_known_verdicts(self): self.assertEqual([check(w) for w in WAYS], [(True, False), (True, True), (False, True), (False, False)])
    def test_unsynced_write_may_be_absent_partial_or_whole(self):
        d = Disk({"f": OLD}); d.write("f", NEW); self.assertEqual({s["f"] for s in d.after[-1]}, {OLD, b"", NEW[:6], NEW})
    def test_synced_write_is_certain(self):
        d = Disk({"f": OLD}); d.write("f", NEW); d.fsync("f"); self.assertEqual(d.after[-1], [{"f": NEW}])
    def test_new_name_is_uncertain_until_the_directory_is_synced(self):
        d = Disk({}); d.create("a"); d.fsync("a"); self.assertIn({}, d.after[-1]); d.fsync_dir(); self.assertEqual(d.after[-1], [{"a": b""}])
if __name__ == "__main__": unittest.main()
