"""Calendário forense para a contagem de prazos em dias úteis (CPC/2015).

Um dia é considerado útil para a contagem quando é segunda a sexta, não é
feriado nacional nem feriado local informado pelo usuário, e não está no
recesso forense de 20 de dezembro a 20 de janeiro, inclusive (art. 220).

Esta biblioteca trata os dias de recesso como não úteis também para fixar
a data de publicação e o início da contagem (art. 224, §§ 2º e 3º), o que
corresponde à prática usual dos tribunais na suspensão do curso dos prazos.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable

from prazos_cpc.feriados import carregar_feriados_locais, feriados_nacionais, nome_feriado_nacional

# Recesso forense: 20 de dezembro a 20 de janeiro, inclusive (art. 220 do CPC).
_RECESSO_INICIO = (12, 20)
_RECESSO_FIM = (1, 20)


class CalendarioForense:
    """Calendário de dias úteis para prazos processuais cíveis.

    Parameters
    ----------
    feriados_locais:
        Datas adicionais sem expediente (feriados estaduais, municipais
        ou pontos facultativos do tribunal). Pode ser um iterável de
        ``date`` ou o caminho de um arquivo de texto.
    """

    def __init__(self, feriados_locais: str | Iterable[date] | None = None) -> None:
        self._feriados_locais: frozenset[date] = (
            carregar_feriados_locais(feriados_locais) if feriados_locais is not None else frozenset()
        )
        self._cache_nacionais: dict[int, dict[date, str]] = {}

    @property
    def feriados_locais(self) -> frozenset[date]:
        """Conjunto imutável dos feriados locais configurados."""
        return self._feriados_locais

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
        """Indica se a data foi informada como feriado local."""
        return dia in self._feriados_locais

    def motivo_nao_util(self, dia: date) -> str | None:
        """Razão pela qual o dia não é útil, ou None se for dia útil."""
        if self.em_recesso(dia):
            return "recesso forense (art. 220 do CPC)"
        if self.eh_fim_de_semana(dia):
            return "sábado" if dia.weekday() == 5 else "domingo"
        if self.eh_feriado_nacional(dia):
            return nome_feriado_nacional(dia) or "feriado nacional"
        if self.eh_feriado_local(dia):
            return "feriado local"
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
