"""Small local performance acceptance with synthetic fixtures, not a stress test."""
import statistics, tempfile, time,sys,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from test_release import server, request

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='sintomar-load-') as data, server(ROOT,Path(data)) as (url,_):
    for i in range(300):
        patient=request(url,'/api/pacientes',{'nome':f'Paciente Fictício {i:03}','data_nascimento':'29/02/2000','telefone':'(11) 91234-5678'})
        if i<60:
            request(url,'/api/diagnostico/executar',{'paciente_id':patient['id'],'peso_kg':70,'altura_cm':175,'temperatura_c':36.5})
    routes=(('/api/pacientes',300),('/api/diagnostico/historico',60),('/api/biblioteca',29))
    def one(item):
        path,count=item; start=time.perf_counter();result=request(url,path)
        assert len(result)==count,(path,len(result),count)
        return path,1000*(time.perf_counter()-start)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(one,routes*12))
    print('300 cadastros, 60 avaliações, 36 leituras, 4 tarefas concorrentes; todas completas.')
    evidence={}
    for path,_ in routes:
        values=sorted(v for p,v in results if p==path)
        print(path,'mediana ms',round(statistics.median(values),1),'máx ms',round(max(values),1))
        evidence[path]={'mediana_ms':round(statistics.median(values),1),'maximo_ms':round(max(values),1),'leituras':len(values)}
    if len(sys.argv)>1:
        target=Path(sys.argv[1]).resolve();target.mkdir(parents=True,exist_ok=True);(target/'desempenho.json').write_text(json.dumps({'cadastros':300,'avaliacoes':60,'concorrencia':4,'rotas':evidence},indent=2),encoding='utf-8')
