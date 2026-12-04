import tempfile, unittest
from pathlib import Path
from app.database import Database

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Database(Path(self.tmp.name)/'test.db')
    def tearDown(self): self.tmp.cleanup()
    def test_crud_and_totals(self):
        data={'kind':'Income','amount':100.0,'category':'Wolt','tx_date':'2026-12-04','description':'Shift','include_report':1}
        tx_id=self.db.add_transaction(data)
        self.assertEqual(len(self.db.list_transactions()),1)
        self.assertEqual(self.db.totals()[0],100.0)
        data['amount']=80.0; self.db.update_transaction(tx_id,data)
        self.assertEqual(self.db.get_transaction(tx_id)['amount'],80.0)
        self.db.delete_transaction(tx_id)
        self.assertEqual(len(self.db.list_transactions()),0)

if __name__ == '__main__': unittest.main()
