"""Final acceptance on a disposable history exceeding the documentary window."""
import io, statistics, tempfile, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from pypdf import PdfReader
from test_release import server, request

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='sintomar-v23-volume-') as data,server(ROOT,Path(data)) as (url,_):
    patient=request(url,'/api/pacientes',{'nome':'Paciente Fictício Volume','data_nascimento':'01/01/2000'});pid=patient['id']
    records=[];start=time.perf_counter()
    for i in range(505):
        payload={'paciente_id':pid,'temperatura_c':36.5,'contexto_clinico':{'observacoes':f'Nota documental fictícia {i:03}'}}
        if i<5 or i>=503:payload['sintomas']=['dor de cabeça']
        if i==502:payload['sintomas_negados']=['dor de cabeça']
        records.append(request(url,'/api/diagnostico/executar',payload))
    print(f'505 avaliações sintéticas gravadas pela API em {time.perf_counter()-start:.2f}s',flush=True)
    base='/api/diagnostico/continuidade/'+pid
    def get(resource='',**params):return request(url,base+resource+('?' + urlencode(params) if params else ''))
    timeline=get();assert timeline['total']==505 and timeline['amostra_recorrencia']==500
    assert timeline['recorrentes']==[{'nome':'dor de cabeça','presentes':2,'negados':1}]
    last=get(pagina=26,limite=20);assert len(last['itens'])==5 and {i['id'] for i in last['itens']}=={r['id'] for r in records[:5]}
    context=get('/contexto',categoria='anotacoes');assert context['total_avaliacoes']==505 and context['avaliadas']==500 and context['total_com_registro']==500
    lastcontext=get('/contexto',categoria='anotacoes',pagina=25,limite=20);assert len(lastcontext['itens'])==20
    assert records[0]['id'] not in {i['avaliacao_id'] for i in lastcontext['itens']}
    old={'inicio':records[0]['data_hora'],'fim':records[5]['data_hora']}
    older=get(**old);assert older['total']==5 and older['recorrentes'][0]['presentes']==5
    oldcontext=get('/contexto',categoria='anotacoes',**old);assert oldcontext['total_com_registro']==5 and records[0]['id'] in {i['avaliacao_id'] for i in oldcontext['itens']}
    compared=get('/comparacao',primeira=records[0]['id'],segunda=records[-1]['id']);assert compared['primeira']['id']==records[0]['id'] and compared['segunda']['id']==records[-1]['id']
    def export(**params):
        with urlopen(url+'/api/pacientes/'+pid+'/prontuario/pdf?'+urlencode(params),timeout=30) as r:
            assert r.headers.get('Cache-Control')=='no-store'
            reader=PdfReader(io.BytesIO(r.read()));return '\n'.join(p.extract_text() or '' for p in reader.pages),len(reader.pages)
    text,pages=export(confirmacao=True,incluir_contexto=True,limite=50)
    assert '50 de 505 avaliações' in text
    for rec in records[-50:]:assert rec['id'] in text
    assert records[-51]['id'] not in text and records[0]['id'] not in text
    oldtext,_=export(confirmacao=True,incluir_contexto=True,limite=50,**old)
    assert '5 de 5 avaliações' in oldtext and records[0]['id'] in oldtext and records[5]['id'] not in oldtext
    try:export(confirmacao=True,limite=51);raise AssertionError('limite incorreto')
    except HTTPError as e:assert e.code==422
    print(f'Janela de 500, data antiga, paginação 25/26, recorrências, comparação antiga/recente, PDF 50 ({pages} páginas) e limite 51 recusado: OK',flush=True)
    routes=[('',{}),('/contexto',{'categoria':'anotacoes'}),('/comparacao',{'primeira':records[0]['id'],'segunda':records[-1]['id']})]
    def one(item):
        resource,params=item;start=time.perf_counter();result=get(resource,**params)
        assert result;return resource,1000*(time.perf_counter()-start)
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(one,routes*12))
    for resource,_ in routes:
        values=[v for r,v in results if r==resource]
        print(resource or '/linha-do-tempo','mediana ms',round(statistics.median(values),1),'máx ms',round(max(values),1))
    print('36 consultas locais, até 4 simultâneas: OK',flush=True)
