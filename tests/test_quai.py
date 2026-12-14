import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import datetime
from run import allocate, collect, reconcile, day


class Quai(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=collect()
        cls.days,cls.orders,cls.rejected,cls.audit=reconcile(*cls.inputs)

    def test_population(self):
        self.assertEqual(len(self.orders),2000)
        self.assertEqual(len({r['jour'] for r in self.orders}),21)
        self.assertEqual(len({r['site'] for r in self.orders}),2)

    def test_capacite(self):
        row=next(x for x in self.days if x['site']=='Cergy' and x['date']=='2026-12-21')
        self.assertEqual((row['retard'],row['cadence']),(25,10))
        self.assertEqual(allocate(row['retard'],row['cadence'],2),5)
        self.assertEqual(allocate(25,10,3),0)
        self.assertEqual(allocate(25,10,0),25)
        with self.assertRaises(ValueError):
            allocate(-1,10,2)

    def test_date_operationnelle(self):
        self.assertEqual(day(datetime(2026,12,2,0,45)),'2026-12-01')
        self.assertEqual(day(datetime(2026,12,2,4,0)),'2026-12-02')
        overnight=[x for x in self.orders if x['creneau']=='Nuit']
        self.assertTrue(overnight)
        self.assertTrue(all(x['jour_depart']==x['jour'] and x['premier_depart'][:10]!=x['jour'] for x in overnight))

    def test_premier_depart(self):
        first=self.orders[0]
        self.assertLess(first['premier_depart'],first['sla'])
        self.assertGreater(first['dernier_scan'],first['sla'])
        self.assertEqual(first['ponctuel'],1)

    def test_controle_et_rejeu(self):
        a=self.audit
        self.assertEqual(a['brut'],a['acceptes']+a['doublons']+a['autres'])
        self.assertEqual((a['doublons'],a['autres']),(1,2))
        o,s,h,v=self.inputs
        days,orders,_,audit=reconcile(o,s+s,h,v)
        self.assertEqual(days,self.days)
        self.assertEqual(orders,self.orders)
        self.assertEqual(audit['acceptes'],a['acceptes'])

    def test_rapport_journalier(self):
        today=[x for x in self.days if x['date']=='2026-12-21']
        self.assertEqual(sum(r['dues'] for r in today),11)
        self.assertEqual(sum(r['expediees'] for r in today),85)
        self.assertEqual(sum(r['retard'] for r in today),37)
        self.assertEqual(sum(r['ponctuelles'] for r in self.days),
                         sum(r['ponctuel']==1 for r in self.orders))

    def test_source_absente(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                collect(Path(d))
