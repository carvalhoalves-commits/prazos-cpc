"""Cálculo de prazos processuais cíveis segundo o CPC/2015.

Regras aplicadas
----------------
* Art. 219: a contagem em dias considera apenas dias úteis.
* Art. 220: o curso do prazo fica suspenso de 20 de dezembro a 20 de
  janeiro, inclusive (recesso forense).
* Art. 224, *caput*: o prazo é contado excluindo o dia do começo e
  incluindo o do vencimento. O dia do começo, no sistema do CPC, é o
  da publicação ou intimação; o primeiro dia útil seguinte já entra
  como dia 1 da contagem (art. 224, § 3º).
* Art. 224, § 2º: considera-se data de publicação o primeiro dia útil
  seguinte ao da disponibilização no Diário da Justiça eletrônico (DJEN).
* Art. 224, § 3º: a contagem inicia no primeiro dia útil seguinte ao da
  publicação.
* Arts. 180, 183, 186 e 229: opção de prazo em dobro (MP, Fazenda
  Pública, Defensoria e, nos limites legais, litisconsortes com
  procuradores distintos). No processo eletrônico, o art. 229, § 2º,
  afasta o prazo em dobro do art. 229; a flag apenas dobra os dias
  informados, cabendo ao usuário decidir se a hipótese legal se aplica.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable

from prazos_cpc.calendario import CalendarioForense


@dataclass(frozen=True)
class ResultadoPrazo:
    """Resultado do cálculo de um prazo processual.

    Attributes
    ----------
    disponibilizacao:
        Data da disponibilização no DJEN, se informada.
    publicacao:
        Data de publicação (art. 224, § 2º) ou da intimação tomada como
        marco inicial.
    inicio:
        Primeiro dia da contagem (art. 224, § 3º): primeiro dia útil
        seguinte ao da publicação.
    vencimento:
        Último dia do prazo (incluído na contagem).
    dias:
        Quantidade de dias úteis efetivamente contados (já com o dobro,
        se solicitado).
    dobro:
        Se o prazo foi dobrado.
    dias_contados:
        Lista dos dias úteis que compõem o prazo, do início ao vencimento.
    """

    disponibilizacao: date | None
    publicacao: date
    inicio: date
    vencimento: date
    dias: int
    dobro: bool
    dias_contados: tuple[date, ...]

    def descrever(self) -> str:
        """Relatório textual do cálculo, em português."""
        linhas = []
        if self.disponibilizacao is not None:
            linhas.append(f"Disponibilização no DJEN: {self.disponibilizacao.isoformat()}")
        linhas.append(f"Publicação/intimação:     {self.publicacao.isoformat()}")
        linhas.append(f"Início da contagem:       {self.inicio.isoformat()}")
        linhas.append(f"Vencimento:               {self.vencimento.isoformat()}")
        origem = f"{self.dias // 2} dias úteis, em dobro" if self.dobro else f"{self.dias} dias úteis"
        linhas.append(f"Prazo:                    {origem} ({self.dias} dia(s) útil(eis) contado(s))")
        return "\n".join(linhas)


def data_publicacao(
    disponibilizacao: date,
    calendario: CalendarioForense | None = None,
) -> date:
    """Primeiro dia útil seguinte ao da disponibilização (art. 224, § 2º)."""
    cal = calendario or CalendarioForense()
    return cal.proximo_dia_util(disponibilizacao)


def inicio_da_contagem(
    publicacao: date,
    calendario: CalendarioForense | None = None,
) -> date:
    """Primeiro dia útil seguinte ao da publicação (art. 224, § 3º)."""
    cal = calendario or CalendarioForense()
    return cal.proximo_dia_util(publicacao)


def calcular_prazo(
    dias: int,
    *,
    disponibilizacao: date | None = None,
    publicacao: date | None = None,
    dobro: bool = False,
    feriados_locais: str | Iterable[date] | None = None,
    uf: str | None = None,
    municipio: str | None = None,
    calendario: CalendarioForense | None = None,
) -> ResultadoPrazo:
    """Calcula o vencimento de um prazo processual em dias úteis.

    Informe ``disponibilizacao`` (marco no DJEN) ou ``publicacao``
    (quando a data de publicação ou de intimação já é conhecida). Se as
    duas forem passadas, ``publicacao`` é recalculada a partir da
    disponibilização, que prevalece.

    Parameters
    ----------
    dias:
        Prazo legal em dias (antes da eventual duplicação).
    disponibilizacao:
        Data em que o ato foi disponibilizado no DJEN.
    publicacao:
        Data de publicação ou de intimação, se já conhecida.
    dobro:
        Se verdadeiro, o prazo é contado em dobro (arts. 180, 183, 186
        e 229 do CPC, conforme a hipótese).
    feriados_locais:
        Feriados extras (iterável de datas ou caminho de arquivo).
    uf:
        Sigla da UF para incluir feriados estaduais embutidos.
    municipio:
        Município com tabela embutida (ex.: ``"feira-de-santana"``).
    calendario:
        Calendário já configurado; se omitido, cria-se um com os
        ``feriados_locais``, a ``uf`` e o ``municipio`` informados.

    Returns
    -------
    ResultadoPrazo
        Marcos do prazo e lista dos dias úteis contados.

    Raises
    ------
    ValueError
        Se ``dias`` for menor que 1 ou se nenhum marco inicial for informado.
    """
    if dias < 1:
        raise ValueError(f"O prazo deve ser de pelo menos 1 dia, recebido {dias}.")
    if disponibilizacao is None and publicacao is None:
        raise ValueError("Informe a data de disponibilização no DJEN ou a de publicação/intimação.")

    cal = calendario or CalendarioForense(
        feriados_locais=feriados_locais, uf=uf, municipio=municipio
    )
    disponib = disponibilizacao
    if disponib is not None:
        publicacao = data_publicacao(disponib, cal)
    assert publicacao is not None

    dias_efetivos = dias * 2 if dobro else dias
    inicio = inicio_da_contagem(publicacao, cal)
    dias_contados = tuple(cal.listar_dias_uteis(inicio, dias_efetivos))
    vencimento = dias_contados[-1]
    return ResultadoPrazo(
        disponibilizacao=disponib,
        publicacao=publicacao,
        inicio=inicio,
        vencimento=vencimento,
        dias=dias_efetivos,
        dobro=dobro,
        dias_contados=dias_contados,
    )
