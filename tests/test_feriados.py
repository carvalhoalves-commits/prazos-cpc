"""Testes dos feriados nacionais e do cálculo da Páscoa."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from prazos_cpc.feriados import (
    carregar_feriados_locais,
    feriados_moveis,
    feriados_nacionais,
    nome_feriado_nacional,
    pascoa,
)

# Datas canônicas da Páscoa gregoriana, usadas para validar o algoritmo.
_PASCOAS = {
    2020: date(2020, 4, 12),
    2021: date(2021, 4, 4),
    2022: date(2022, 4, 17),
    2023: date(2023, 4, 9),
    2024: date(2024, 3, 31),
    2025: date(2025, 4, 20),
    2026: date(2026, 4, 5),
    2027: date(2027, 3, 28),
    2028: date(2028, 4, 16),
}


@pytest.mark.parametrize("ano, esperado", list(_PASCOAS.items()))
def test_pascoa_anos_conhecidos(ano: int, esperado: date) -> None:
    assert pascoa(ano) == esperado


def test_pascoa_rejeita_ano_pre_gregoriano() -> None:
    with pytest.raises(ValueError, match="1583"):
        pascoa(1582)


def test_carnaval_sexta_santa_e_corpus_christi_2024() -> None:
    moveis = feriados_moveis(2024)
    assert moveis[date(2024, 2, 12)] == "Segunda-feira de Carnaval"
    assert moveis[date(2024, 2, 13)] == "Terça-feira de Carnaval"
    assert moveis[date(2024, 3, 29)] == "Sexta-feira Santa"
    assert moveis[date(2024, 5, 30)] == "Corpus Christi"


def test_carnaval_sexta_santa_e_corpus_christi_2026() -> None:
    # Páscoa 2026: 5 de abril. Carnaval: 16 e 17 de fevereiro.
    moveis = feriados_moveis(2026)
    assert date(2026, 2, 16) in moveis
    assert date(2026, 2, 17) in moveis
    assert date(2026, 4, 3) in moveis  # Sexta-feira Santa
    assert date(2026, 6, 4) in moveis  # Corpus Christi


def test_feriados_fixos_presentes() -> None:
    mapa = feriados_nacionais(2026)
    assert mapa[date(2026, 1, 1)] == "Confraternização Universal"
    assert mapa[date(2026, 4, 21)] == "Tiradentes"
    assert mapa[date(2026, 5, 1)] == "Dia do Trabalho"
    assert mapa[date(2026, 9, 7)] == "Independência do Brasil"
    assert mapa[date(2026, 10, 12)] == "Nossa Senhora Aparecida"
    assert mapa[date(2026, 11, 2)] == "Finados"
    assert mapa[date(2026, 11, 15)] == "Proclamação da República"
    assert mapa[date(2026, 12, 25)] == "Natal"


def test_consciencia_negra_so_a_partir_de_2024() -> None:
    assert date(2023, 11, 20) not in feriados_nacionais(2023)
    assert feriados_nacionais(2024)[date(2024, 11, 20)].startswith("Dia Nacional de Zumbi")
    assert date(2026, 11, 20) in feriados_nacionais(2026)


def test_nome_feriado_nacional() -> None:
    assert nome_feriado_nacional(date(2026, 9, 7)) == "Independência do Brasil"
    assert nome_feriado_nacional(date(2026, 9, 8)) is None


def test_carregar_feriados_locais_de_iteravel() -> None:
    datas = [date(2026, 6, 24), date(2026, 12, 8)]
    assert carregar_feriados_locais(datas) == frozenset(datas)


def test_carregar_feriados_locais_de_arquivo(tmp_path: Path) -> None:
    caminho = tmp_path / "feriados.txt"
    caminho.write_text(
        "# Feriados municipais de exemplo\n"
        "2026-06-24  São João\n"
        "2026-12-08# Nossa Senhora da Conceição\n"
        "\n"
        "2026-07-02\n",
        encoding="utf-8",
    )
    obtido = carregar_feriados_locais(str(caminho))
    assert obtido == frozenset(
        {date(2026, 6, 24), date(2026, 12, 8), date(2026, 7, 2)}
    )


def test_carregar_feriados_locais_rejeita_linha_invalida(tmp_path: Path) -> None:
    caminho = tmp_path / "ruim.txt"
    caminho.write_text("24/06/2026\n", encoding="utf-8")
    with pytest.raises(ValueError, match="linha 1"):
        carregar_feriados_locais(str(caminho))
