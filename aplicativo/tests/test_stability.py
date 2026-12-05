"""Isolated synthetic regression suite; never opens default patient data."""
import os
import sys
import tempfile
import unittest
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from iniciar import configurar_dados


class Stability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.temp.name)
        configurar_dados(cls.folder)
        os.environ['BACKUP_SCHEDULER_ENABLED'] = 'false'
        from alembic import command
        from alembic.config import Config
        cfg = Config(str(ROOT / 'backend' / 'alembic.ini'))
        cfg.set_main_option('script_location', str(ROOT / 'backend' / 'migrations'))
        command.upgrade(cfg, 'head')
        from app.main import app
        from fastapi.testclient import TestClient
        cls.api = TestClient(app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        from app.database import engine
        cls.api.close()
        engine.dispose()
        cls.temp.cleanup()

    def patient(self):
        r = self.api.post('/pacientes', json={'nome':'Paciente Fictício','data_nascimento':'29/02/2000','telefone':'(11) 98765-4321','cep':'12345-678'})
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()

    def test_invalid_patient_fields(self):
        for data in ({'nome':'  '}, {'nome':'Teste','telefone':'123'}, {'nome':'Teste','cep':'123'}, {'nome':'Teste','data_nascimento':'31/02/2000'}, {'nome':'Teste','data_nascimento':'01/01/2999'}):
            with self.subTest(data=data):
                self.assertEqual(self.api.post('/pacientes', json=data).status_code, 422)

    def test_update_required_name(self):
        p = self.patient()
        self.assertEqual(self.api.put('/pacientes/'+p['id'], json={'nome':None}).status_code, 422)
        self.assertEqual(self.api.put('/pacientes/'+p['id'], json={'telefone':'(11) 1234-5678'}).status_code, 200)

    def test_normalization(self):
        r=self.api.post('/pacientes',json={'nome':'  Teste Fictício  ','telefone':'11987654321','celular':'1134567890','cep':'12345678','contato_emergencia_telefone':'11912345678'})
        self.assertEqual(r.status_code,201,r.text)
        p=r.json()
        self.assertEqual((p['nome'],p['telefone'],p['celular'],p['cep'],p['contato_emergencia_telefone']),('Teste Fictício','(11) 98765-4321','(11) 3456-7890','12345-678','(11) 91234-5678'))
        self.assertEqual(self.api.put('/pacientes/'+p['id'],json={'telefone':''}).json()['telefone'],None)

    def test_age(self):
        from app.utils import idade_medida
        self.assertEqual(idade_medida('01/12/2000',date(2026,11,30))[0],25)
        self.assertEqual(idade_medida('30/11/2000',date(2026,11,30))[0],26)
        self.assertEqual(idade_medida('31/02/2000',date(2026,11,30)),(None,None))

    def test_measurements_and_encryption(self):
        p = self.patient()
        body={'paciente_id':p['id'],'peso_kg':70,'altura_cm':175,'temperatura_c':36.5,'glicemia':{'valor':95,'contexto':'Jejum','tipo':'Capilar','horario':'2026-11-30T09:00:00-03:00'}}
        r=self.api.post('/diagnostico/executar',json=body)
        self.assertEqual(r.status_code,200,r.text)
        d=r.json(); self.assertEqual(d['antropometria']['imc'],22.86)
        detail=self.api.get('/diagnostico/historico/'+d['id']).json()
        self.assertEqual(detail['glicemia']['valor'],95)
        self.assertEqual(detail['glicemia']['contexto'],'Jejum')
        self.assertEqual(detail['temperatura_c'],36.5)
        self.assertEqual(len(self.api.get('/diagnostico/medicoes/'+p['id']).json()),2)
        with closing(sqlite3.connect(self.folder/'sintomar.db')) as db:
            raw=db.execute('SELECT telefone, cep FROM pacientes WHERE id=?',(p['id'],)).fetchone()
            self.assertTrue(all(v.startswith('gAAAA') for v in raw))
            raw=db.execute('SELECT antropometria, registro_clinico FROM diagnosticos WHERE id=?',(d['id'],)).fetchone()
            self.assertTrue(all(v.startswith('gAAAA') for v in raw))
        for patch in ({'peso_kg':0},{'altura_cm':0},{'temperatura_c':0},{'glicemia':{**body['glicemia'],'valor':0}},{'glicemia':{**body['glicemia'],'horario':'2026-11-30T09:00:00'}}):
            self.assertEqual(self.api.post('/diagnostico/executar',json={**body,**patch}).status_code,422)

    def test_history_period(self):
        r=self.api.get('/diagnostico/historico',params={'inicio':'2026-11-30T00:00:00Z','fim':'2026-11-29T00:00:00Z'})
        self.assertEqual(r.status_code,422)

    def test_backup_restore(self):
        from app.backup import criar_backup, restaurar_backup
        from app.database import engine
        p=self.patient()
        backup=criar_backup('manual')
        self.assertTrue(backup.sucesso,backup.mensagem)
        self.assertTrue(backup.integridade_verificada)
        self.assertEqual(self.api.put('/pacientes/'+p['id'],json={'nome':'Alteração fictícia'}).status_code,200)
        engine.dispose()
        restaurar_backup(str(backup.caminho))
        self.assertTrue((self.folder/'sintomar.db.antes_da_restauracao').is_file())
        self.assertEqual(self.api.get('/pacientes/'+p['id']).json()['nome'],p['nome'])
        self.assertEqual(self.api.get('/pacientes/'+p['id']).json()['telefone'],p['telefone'])
        with closing(sqlite3.connect(self.folder/'sintomar.db')) as db:
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')

if __name__ == '__main__':
    unittest.main(verbosity=2)
