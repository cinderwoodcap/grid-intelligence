import json
import unittest
from copy import deepcopy
from pathlib import Path
from grid_screen import evaluate, screen, sensitivity

class GridScreenTests(unittest.TestCase):
    def setUp(self):
        d=json.loads((Path(__file__).parent/'examples/sites.json').read_text())
        self.project=d['project'];self.sites=d['sites']
    def test_pue(self):
        r=evaluate(self.sites[0],self.project)
        self.assertAlmostEqual(r['required_facility_mw'],61)
        self.assertAlmostEqual(r['max_supported_it_mw'],72/1.22)
    def test_annual_power(self):
        r=evaluate(self.sites[0],self.project)
        self.assertAlmostEqual(r['annual_facility_mwh'],61*8760*.85)
        self.assertAlmostEqual(r['annual_demand_usd'],61*1000*11*12)
        self.assertAlmostEqual(r['annual_power_cost_usd'],r['annual_energy_usd']+r['annual_demand_usd'])
    def test_capacity_shortfall(self):
        r=evaluate(self.sites[2],self.project)
        self.assertEqual(r['status'],'not ready')
        self.assertAlmostEqual(r['facility_mw_shortfall'],9.5)
    def test_missing_evidence(self):
        self.assertEqual(evaluate(self.sites[1],self.project)['status'],'conditional')
    def test_late_energization(self):
        self.assertIn('energization after required date',evaluate(self.sites[3],self.project)['flags'])
    def test_unknown_energization(self):
        self.assertEqual(evaluate(self.sites[5],self.project)['status'],'not ready')
    def test_ranking_gates_before_cost(self):
        r=screen(self.sites,self.project)
        self.assertEqual(r[0]['site_id'],'S01')
        self.assertEqual(r[1]['status'],'screen pass')
        self.assertEqual(r[2]['status'],'conditional')
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            screen(self.sites+[self.sites[0]],self.project)
    def test_invalid_pue(self):
        s=deepcopy(self.sites[0]);s['pue']=.9
        with self.assertRaises(ValueError):
            evaluate(s,self.project)
    def test_sensitivity(self):
        self.assertEqual(len(sensitivity(self.sites,self.project)),54)

if __name__=='__main__':
    unittest.main()
