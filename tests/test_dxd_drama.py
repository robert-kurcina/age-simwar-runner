import unittest
from fractions import Fraction
from age_runtime.core import dxd, dxd_drama, dxd_inspiration


class DramaTests(unittest.TestCase):
    def setUp(self):
        self.attrs = {"INT":9,"KNO":12,"PRE":10,"POW":8}
        self.pool = dxd_drama.initial()

    def award(self, scene, reference):
        return dxd_drama.award(self.pool,self.attrs,scene=scene,spotlight="focus",
                              affordance="emotional_commitment",reference=reference)

    def test_capacity_and_scene_limit(self):
        self.assertEqual(dxd_drama.capacity(self.attrs),3)
        self.assertEqual(dxd_drama.capacity(dict.fromkeys(self.attrs,3)),1)
        self.assertTrue(self.award(0,"test:0"))
        self.assertFalse(self.award(0,"test:1"))
        self.assertTrue(self.award(1,"test:1"))
        self.assertTrue(self.award(2,"test:2"))
        self.assertFalse(self.award(3,"test:3"))
        self.assertEqual(self.pool["available"],3)

    def test_spend_and_session(self):
        self.award(0,"test:0")
        self.award(1,"test:1")
        with self.assertRaises(ValueError):
            dxd_drama.spend(self.pool,self.attrs,"CCA",1,"test:2")
        with self.assertRaises(ValueError):
            dxd_drama.spend(self.pool,self.attrs,"POW",3,"test:2")
        dxd_drama.spend(self.pool,self.attrs,"POW",1,"test:2")
        self.assertFalse(self.award(2,"test:2"))
        with self.assertRaises(ValueError):
            dxd_drama.spend(self.pool,self.attrs,"POW",1,"test:2")
        self.assertEqual(dxd_drama.close_session(self.pool),1)
        self.assertEqual(self.pool["available"],0)
        self.assertEqual(self.pool["session"],1)

    def test_additional_base_dice(self):
        result = dxd.test("drama",base=5,favor=1,bonus=1,penalty=1)
        self.assertEqual(len(result["active"]["kept"]),6)
        result = dxd.opposed("drama",active_raw=7,target_raw=7,active_drama=3,
                             active_favor=1,active_penalty=1)
        self.assertEqual(len(result["active"]["kept"]),6)
        self.assertEqual(len(result["opponent"]["kept"]),2)
        self.assertEqual(dxd_inspiration.probability(tn=5,base=5),Fraction(1))
        self.assertGreater(dxd_inspiration.opposed_probability(active_raw=7,target_raw=7,active_drama=3),
                           dxd_inspiration.opposed_probability(active_raw=7,target_raw=7))


if __name__ == "__main__":
    unittest.main()
