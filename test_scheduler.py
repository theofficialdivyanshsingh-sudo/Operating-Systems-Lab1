import unittest, copy
from scheduler import run, validate

P = [dict(pid="P1",at=0,bt=5,pr=2), dict(pid="P2",at=1,bt=3,pr=1),
     dict(pid="P3",at=2,bt=8,pr=3), dict(pid="P4",at=3,bt=6,pr=2)]

class T(unittest.TestCase):
    def test_fcfs_valid(self):
        _, m = run("FCFS", P)
        self.assertEqual([r["ct"] for r in m["rows"]], [5, 8, 16, 22])
        self.assertAlmostEqual(m["avg_wt"], 5.75)
    def test_original_preserved(self):
        s = copy.deepcopy(P)
        for a in ("FCFS","SJF","SRTF","PRIORITY","RR"): run(a, P)
        self.assertEqual(P, s)
    def test_idle_boundary(self):
        tl, m = run("FCFS", [dict(pid="A",at=3,bt=2,pr=0)])
        self.assertEqual(m["idle"], [(0, 3)])
    def test_single_unit(self):
        _, m = run("RR", [dict(pid="A",at=0,bt=1,pr=0)], 1)
        self.assertEqual(m["rows"][0]["ct"], 1)
    def test_invalid(self):
        for bad in ([dict(pid="A",at=0,bt=0,pr=0)], [dict(pid="A",at=-1,bt=1,pr=0)],
                    [], [dict(pid="A",at=0,bt=1,pr=0)]*2):
            with self.assertRaises(ValueError): validate(bad)
        with self.assertRaises(ValueError): run("RR", P, 0)

if __name__ == "__main__": unittest.main()
