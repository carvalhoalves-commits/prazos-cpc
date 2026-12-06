"""prazos-cpc: cálculo de prazos processuais cíveis pelo CPC/2015."""

from prazos_cpc.calendario import CalendarioForense
from prazos_cpc.feriados import feriados_nacionais, pascoa
from prazos_cpc.locais import feriados_locais_embutidos
from prazos_cpc.prazos import ResultadoPrazo, calcular_prazo, data_publicacao, inicio_da_contagem

__version__ = "0.1.1"
__all__ = [
    "CalendarioForense",
    "ResultadoPrazo",
    "calcular_prazo",
    "data_publicacao",
    "feriados_locais_embutidos",
    "feriados_nacionais",
    "inicio_da_contagem",
    "pascoa",
    "__version__",
]
