"""List installed distribution metadata for local deployment documentation."""
import json
from importlib.metadata import distributions

def inventario():
    rows=[]
    for d in distributions():
        m=d.metadata;classes=[c for c in (m.get_all('Classifier') or []) if c.startswith('License ::')]
        declared=(m.get('License') or '').splitlines()
        license=m.get('License-Expression') or (declared[0][:200] if declared else '') or ('; '.join(classes) if classes else 'Não informada')
        rows.append({'nome':m.get('Name') or 'Não informado','versao':d.version,'licenca_declarada':license,'classificadores':classes})
    return sorted(rows,key=lambda r:r['nome'].casefold())

if __name__=='__main__':print(json.dumps(inventario(),ensure_ascii=False,indent=2))
