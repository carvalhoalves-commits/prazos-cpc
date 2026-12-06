"""Feriados nacionais e móveis usados na contagem de prazos do CPC/2015.

Os feriados fixos seguem a legislação federal. O Dia Nacional de Zumbi e da
Consciência Negra (20 de novembro) é feriado nacional a partir de 2024
(Lei n. 14.759/2023).

Os feriados móveis (segunda e terça de Carnaval, Sexta-feira Santa e Corpus
Christi) são calculados a partir da Páscoa, pelo algoritmo gregoriano de
Meeus/Jones/Butcher. Carnaval e Corpus Christi, embora nem sempre figurem
como feriado nacional formal, são tradicionalmente sem expediente forense
e por isso entram no calendário padrão desta biblioteca.

Pontos facultativos não são incluídos automaticamente. Feriados estaduais
e alguns municipais podem ser ativados pela UF e pelo município
(veja ``prazos_cpc.locais``); os demais continuam a ser informados como
feriados locais avulsos.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable

# (mês, dia, nome, ano mínimo de vigência como feriado nacional)
_FERIADOS_FIXOS: tuple[tuple[int, int, str, int], ...] = (
    (1, 1, "Confraternização Universal", 0),
    (4, 21, "Tiradentes", 0),
    (5, 1, "Dia do Trabalho", 0),
    (9, 7, "Independência do Brasil", 0),
    (10, 12, "Nossa Senhora Aparecida", 0),
    (11, 2, "Finados", 0),
    (11, 15, "Proclamação da República", 0),
    (11, 20, "Dia Nacional de Zumbi e da Consciência Negra", 2024),
    (12, 25, "Natal", 0),
)


def pascoa(ano: int) -> date:
    """Retorna o domingo de Páscoa no calendário gregoriano.

    Usa o algoritmo de Meeus/Jones/Butcher, adequado para anos do
    calendário gregoriano (a partir de 1583).
    """
    if ano < 1583:
        raise ValueError(f"O algoritmo gregoriano da Páscoa exige ano >= 1583, recebido {ano}.")
    a = ano % 19
    b = ano // 100
    c = ano % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mes = (h + l_ - 7 * m + 114) // 31
    dia = ((h + l_ - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def feriados_moveis(ano: int) -> dict[date, str]:
    """Feriados móveis do ano, indexados pela data.

    - Segunda-feira de Carnaval: 48 dias antes da Páscoa
    - Terça-feira de Carnaval: 47 dias antes da Páscoa
    - Sexta-feira Santa: 2 dias antes da Páscoa
    - Corpus Christi: 60 dias depois da Páscoa
    """
    easter = pascoa(ano)
    return {
        easter - timedelta(days=48): "Segunda-feira de Carnaval",
        easter - timedelta(days=47): "Terça-feira de Carnaval",
        easter - timedelta(days=2): "Sexta-feira Santa",
        easter + timedelta(days=60): "Corpus Christi",
    }


def feriados_nacionais(ano: int) -> dict[date, str]:
    """Mapa data → nome com todos os feriados nacionais do ano (fixos e móveis)."""
    if ano < 1:
        raise ValueError(f"Ano inválido: {ano}.")
    resultado: dict[date, str] = {}
    for mes, dia, nome, desde in _FERIADOS_FIXOS:
        if ano >= desde:
            resultado[date(ano, mes, dia)] = nome
    resultado.update(feriados_moveis(ano))
    return dict(sorted(resultado.items()))


def nome_feriado_nacional(dia: date) -> str | None:
    """Nome do feriado nacional na data, ou None se não for feriado nacional."""
    return feriados_nacionais(dia.year).get(dia)


def carregar_feriados_locais(origem: str | Iterable[date]) -> frozenset[date]:
    """Lê feriados locais de um iterável de datas ou de um arquivo de texto.

    No arquivo, cada linha deve conter uma data ISO (AAAA-MM-DD). Linhas
    vazias e linhas iniciadas por ``#`` são ignoradas. É permitido um
    comentário após a data, separado por espaço ou ``#``.
    """
    if isinstance(origem, str):
        datas: list[date] = []
        with open(origem, encoding="utf-8") as arquivo:
            for numero, linha in enumerate(arquivo, start=1):
                bruta = linha.strip()
                if not bruta or bruta.startswith("#"):
                    continue
                token = bruta.replace("#", " ").split()[0]
                try:
                    datas.append(date.fromisoformat(token))
                except ValueError as exc:
                    raise ValueError(
                        f"Data inválida na linha {numero} de {origem!r}: {token!r}."
                    ) from exc
        return frozenset(datas)
    return frozenset(origem)
