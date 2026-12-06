"""Calendário forense para a contagem de prazos em dias úteis (CPC/2015).

Um dia é considerado útil para a contagem quando é segunda a sexta, não é
feriado nacional nem feriado local (informado pelo usuário ou escolhido
pela UF/município na tabela embutida), e não está no
recesso forense de 20 de dezembro a 20 de janeiro, inclusive (art. 220).

Esta biblioteca trata os dias de recesso como não úteis também para fixar
a data de publicação e o início da contagem (art. 224, §§ 2º e 3º), o que
corresponde à prática usual dos tribunais na suspensão do curso dos prazos.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable

from prazos_cpc.feriados import carregar_feriados_locais, feriados_nacionais
from prazos_cpc.locais import (
    feriados_locais_embutidos,
    nome_feriado_local,
    nome_feriado_nacional_anotado,
    resolver_localidade,
)

# Recesso forense: 20 de dezembro a 20 de janeiro, inclusive (art. 220 do CPC).
_RECESSO_INICIO = (12, 20)
_RECESSO_FIM = (1, 20)


class CalendarioForense:
    """Calendário de dias úteis para prazos processuais cíveis.

    Parameters
    ----------
    feriados_locais:
        Datas adicionais sem expediente (arquivo ou iterável de
        ``date``), somadas à tabela embutida se ``uf`` ou
        ``municipio`` forem informados.
    uf:
        Sigla da unidade da federação (ex.: ``"BA"``), para incluir
        os feriados estaduais embutidos.
    municipio:
        Município com tabela embutida (ex.: ``"feira-de-santana"``,
        ``"salvador"``, ``"brasilia"``). A UF, se omitida, é inferida.
    """

    def __init__(
        self,
        feriados_locais: str | Iterable[date] | None = None,
        *,
        uf: str | None = None,
        municipio: str | None = None,
    ) -> None:
        self._uf, self._municipio = resolver_localidade(uf, municipio)
        self._feriados_locais: frozenset[date] = (
            carregar_feriados_locais(feriados_locais) if feriados_locais is not None else frozenset()
        )
        self._cache_nacionais: dict[int, dict[date, str]] = {}
        self._cache_embutidos: dict[int, dict[date, str]] = {}

    @property
    def feriados_locais(self) -> frozenset[date]:
        """Conjunto imutável dos feriados locais configurados via arquivo ou lista."""
        return self._feriados_locais

    @property
    def uf(self) -> str | None:
        """UF usada para a tabela embutida de feriados locais, se houver."""
        return self._uf

    @property
    def municipio(self) -> str | None:
        """Slug do município da tabela embutida, se houver."""
        return self._municipio

    def feriados_embutidos_do_ano(self, ano: int) -> dict[date, str]:
        """Feriados estaduais e municipais embutidos do ano, com cache interno."""
        if ano not in self._cache_embutidos:
            self._cache_embutidos[ano] = feriados_locais_embutidos(
                ano, uf=self._uf, municipio=self._municipio
            )
        return self._cache_embutidos[ano]

    def feriados_nacionais_do_ano(self, ano: int) -> dict[date, str]:
        """Feriados nacionais do ano, com cache interno."""
        if ano not in self._cache_nacionais:
            self._cache_nacionais[ano] = feriados_nacionais(ano)
        return self._cache_nacionais[ano]

    def em_recesso(self, dia: date) -> bool:
        """Indica se a data cai no recesso forense (20/12 a 20/01, inclusive)."""
        return (dia.month == 12 and dia.day >= _RECESSO_INICIO[1]) or (
            dia.month == 1 and dia.day <= _RECESSO_FIM[1]
        )

    def eh_fim_de_semana(self, dia: date) -> bool:
        """Sábado (5) ou domingo (6)."""
        return dia.weekday() >= 5

    def eh_feriado_nacional(self, dia: date) -> bool:
        """Indica se a data é feriado nacional (fixo ou móvel)."""
        return dia in self.feriados_nacionais_do_ano(dia.year)

    def eh_feriado_local(self, dia: date) -> bool:
        """Indica se a data é feriado local (informado ou da tabela embutida)."""
        if dia in self._feriados_locais:
            return True
        return dia in self.feriados_embutidos_do_ano(dia.year)

    def motivo_nao_util(self, dia: date) -> str | None:
        """Razão pela qual o dia não é útil, ou None se for dia útil."""
        if self.em_recesso(dia):
            return "recesso forense (art. 220 do CPC)"
        if self.eh_fim_de_semana(dia):
            return "sábado" if dia.weekday() == 5 else "domingo"
        if self.eh_feriado_nacional(dia):
            return (
                nome_feriado_nacional_anotado(dia, uf=self._uf, municipio=self._municipio)
                or "feriado nacional"
            )
        if self.eh_feriado_local(dia):
            nome = nome_feriado_local(dia, uf=self._uf, municipio=self._municipio)
            return nome or "feriado local"
        return None

    def eh_dia_util(self, dia: date) -> bool:
        """Indica se a data conta como dia útil para prazo processual."""
        return self.motivo_nao_util(dia) is None

    def proximo_dia_util(self, dia: date) -> date:
        """Primeiro dia útil *estritamente posterior* a ``dia``."""
        candidato = dia + timedelta(days=1)
        while not self.eh_dia_util(candidato):
            candidato += timedelta(days=1)
        return candidato

    def dia_util_atual_ou_seguinte(self, dia: date) -> date:
        """A própria data se for dia útil; caso contrário, o próximo dia útil."""
        return dia if self.eh_dia_util(dia) else self.proximo_dia_util(dia)

    def adicionar_dias_uteis(self, inicio: date, dias: int) -> date:
        """Soma ``dias`` dias úteis a partir de ``inicio``, inclusive.

        Se ``inicio`` não for dia útil, a contagem começa no primeiro dia
        útil seguinte. ``dias`` deve ser um inteiro positivo; o resultado
        é o n-ésimo dia útil a contar de ``inicio`` (este, se útil, é o
        primeiro).
        """
        if dias < 1:
            raise ValueError(f"A quantidade de dias úteis deve ser >= 1, recebido {dias}.")
        atual = self.dia_util_atual_ou_seguinte(inicio)
        contados = 1
        while contados < dias:
            atual = self.proximo_dia_util(atual)
            contados += 1
        return atual

    def listar_dias_uteis(self, inicio: date, dias: int) -> list[date]:
        """Lista os ``dias`` dias úteis a partir de ``inicio``, inclusive."""
        if dias < 1:
            raise ValueError(f"A quantidade de dias úteis deve ser >= 1, recebido {dias}.")
        atual = self.dia_util_atual_ou_seguinte(inicio)
        resultado = [atual]
        while len(resultado) < dias:
            atual = self.proximo_dia_util(atual)
            resultado.append(atual)
        return resultado
