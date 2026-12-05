"""Documentary provenance for the existing motor; does not calculate scores."""
from hashlib import sha256
from pathlib import Path

from app.config import SINTOMAS_JSON_PATH
from app.engine import conceito

ROOT=Path(__file__).resolve().parent


def _digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


# The desktop distribution loads one fixed local catalog at startup. It has
# no runtime catalog replacement route. Capture the startup files, not the
# filesystem state at the time an old assessment is opened.
_FINGERPRINTS={"motor_sha256":_digest(ROOT/"engine.py"),
               "catalogo_sha256":_digest(SINTOMAS_JSON_PATH),
               "equivalencias_sha256":_digest(ROOT/"sinonimos19.json")}


def registrar_proveniencia(presentes, negados, resultados):
    """Record input counts and vocabulary used; no interpretation or rescoring."""
    versoes={r.get("versao_motor") for r in resultados if r.get("versao_motor")}
    normalizados_presentes=sorted({conceito(s) for s in presentes})
    normalizados_negados=sorted({conceito(s) for s in negados})
    return {"formato":"24.1", "origem":"catalogo_local", "versao_motor":next(iter(versoes)) if len(versoes)==1 else None,
            **_FINGERPRINTS,"termos_presentes":len(presentes),"grupos_presentes":len(normalizados_presentes),
            "termos_negados":len(negados),"grupos_negados":len(normalizados_negados),
            "negados_normalizados":normalizados_negados}
