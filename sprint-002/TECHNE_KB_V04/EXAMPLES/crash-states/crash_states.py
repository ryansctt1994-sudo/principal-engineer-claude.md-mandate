"""Which states can a crash leave behind, for four ways of saving a file? Standard library, any system.
The disk is a model: contents and names are certain only after their own fsync; before that, a crash may
keep any step of what was done since. Run: python3 crash_states.py"""
import itertools
OLD, NEW = b"old contents", b"new contents"

class Disk:
    def __init__(self, files):
        self.data = {i: [c] for i, c in enumerate(files.values())}      # file number -> versions a crash may keep
        self.names = [dict(zip(files, range(len(files))))]              # directory versions a crash may keep
        self.after = []                                                 # possible states after each operation
    def _done(self):
        states = []
        for names in self.names:
            for picks in itertools.product(*(self.data[i] for i in names.values())): states.append(dict(zip(names, picks)))
        self.after.append(states)
    def _rename_all(self, change): new = dict(self.names[-1]); change(new); self.names.append(new); self._done()
    def create(self, name): i = len(self.data); self.data[i] = [b""]; self._rename_all(lambda n: n.__setitem__(name, i))
    def rename(self, a, b): self._rename_all(lambda n: n.__setitem__(b, n.pop(a)))
    def write(self, name, new): self.data[self.names[-1][name]] += [b"", new[:len(new) // 2], new]; self._done()   # truncated, half, whole
    def fsync(self, name): i = self.names[-1][name]; self.data[i] = self.data[i][-1:]; self._done()
    def fsync_dir(self): self.names = self.names[-1:]; self._done()

def in_place(d): d.write("f", NEW); d.fsync("f")
def rename_nothing_synced(d): d.create("tmp"); d.write("tmp", NEW); d.rename("tmp", "f")
def rename_file_synced(d): d.create("tmp"); d.write("tmp", NEW); d.fsync("tmp"); d.rename("tmp", "f")
def rename_all_synced(d): rename_file_synced(d); d.fsync_dir()
WAYS = (in_place, rename_nothing_synced, rename_file_synced, rename_all_synced)

def check(save):
    """(a crash can leave neither the old nor the new file, a crash after returning can lose the new one)"""
    d = Disk({"f": OLD}); save(d)
    return any(s.get("f") not in (OLD, NEW) for states in d.after for s in states), any(s.get("f") != NEW for s in d.after[-1])

if __name__ == "__main__":
    print(f"{'':26}{'can be torn':>12}{'can be lost':>13}")
    for w in WAYS: torn, lost = check(w); print(f"{w.__name__:26}{'yes' if torn else 'no':>12}{'yes' if lost else 'no':>13}")
