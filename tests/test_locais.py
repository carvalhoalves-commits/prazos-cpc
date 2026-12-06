"""Testes da tabela embutida de feriados estaduais e municipais."""

from __future__ import annotations

from datetime import date

import pytest

from prazos_cpc import CalendarioForense, calcular_prazo, feriados_locais_embutidos
from prazos_cpc.cli import main
from prazos_cpc.locais import (
    nome_feriado_local,
    nome_feriado_nacional_anotado,
    normalizar_municipio,
    normalizar_uf,
    resolver_localidade,
)


def test_independencia_da_bahia() -> None:
    mapa = feriados_locais_embutidos(2026, uf="BA")
    assert mapa[date(2026, 7, 2)] == "Independência da Bahia (Data Magna)"
    cal = CalendarioForense(uf="BA")
    assert not cal.eh_dia_util(date(2026, 7, 2))
    assert "Independência da Bahia" in (cal.motivo_nao_util(date(2026, 7, 2)) or "")
    # sem UF, 2 de julho de 2026 (quinta) é dia útil
    assert CalendarioForense().eh_dia_util(date(2026, 7, 2))


def test_fundacao_de_brasilia_nao_duplica_tiradentes() -> None:
    mapa = feriados_locais_embutidos(2026, uf="DF")
    assert date(2026, 4, 21) not in mapa
    assert date(2026, 11, 30) in mapa
    assert mapa[date(2026, 11, 30)] == "Dia do Evangélico"
    cal = CalendarioForense(uf="DF")
    assert not cal.eh_dia_util(date(2026, 4, 21))
    assert cal.motivo_nao_util(date(2026, 4, 21)) == "Tiradentes / Fundação de Brasília"
    assert not cal.eh_dia_util(date(2026, 11, 30))
    assert cal.motivo_nao_util(date(2026, 11, 30)) == "Dia do Evangélico"
    # sem UF, 30 de novembro de 2026 (segunda) é dia útil
    assert CalendarioForense().eh_dia_util(date(2026, 11, 30))


def test_municipio_feira_de_santana() -> None:
    mapa = feriados_locais_embutidos(2026, municipio="Feira de Santana")
    assert date(2026, 7, 2) in mapa  # estadual da BA, inferido
    assert mapa[date(2026, 6, 24)] == "São João"
    assert mapa[date(2026, 7, 26)] == "Senhora Santana (padroeira)"
    # 18 de setembro não entra: não figura no anexo oficial do TJBA
    assert date(2026, 9, 18) not in mapa
    cal = CalendarioForense(municipio="feira-de-santana")
    assert not cal.eh_dia_util(date(2026, 6, 24))
    assert not cal.eh_dia_util(date(2026, 7, 26))
    assert cal.eh_dia_util(date(2026, 9, 18))


def test_municipio_salvador() -> None:
    mapa = feriados_locais_embutidos(2026, uf="BA", municipio="salvador")
    assert mapa[date(2026, 6, 24)] == "São João"
    assert mapa[date(2026, 12, 8)] == "Nossa Senhora da Conceição"
    assert date(2026, 2, 2) not in mapa  # não consta do anexo do TJBA


def test_outros_estaduais_conhecidos() -> None:
    assert date(2026, 7, 9) in feriados_locais_embutidos(2026, uf="SP")
    assert date(2026, 9, 20) in feriados_locais_embutidos(2026, uf="RS")
    assert date(2026, 3, 6) in feriados_locais_embutidos(2026, uf="PE")
    assert date(2026, 4, 23) in feriados_locais_embutidos(2026, uf="RJ")


def test_calcular_prazo_com_uf_e_municipio() -> None:
    # Disponibilização sexta 19/06/2026; publicação 22/06; início 23/06.
    # Sem feriado local, os 3 dias úteis são 23, 24 e 25.
    # Com São João (quarta, 24/06) em Feira, restam 23, 25 e 26.
    simples = calcular_prazo(3, disponibilizacao=date(2026, 6, 19))
    com_feira = calcular_prazo(
        3, disponibilizacao=date(2026, 6, 19), municipio="feira-de-santana"
    )
    assert simples.vencimento == date(2026, 6, 25)
    assert com_feira.vencimento == date(2026, 6, 26)
    assert date(2026, 6, 24) not in com_feira.dias_contados


def test_normalizacao_e_erros() -> None:
    assert normalizar_uf("ba") == "BA"
    assert normalizar_municipio("Feira de Santana") == "feira-de-santana"
    assert normalizar_municipio("Brasília") == "brasilia"
    assert resolver_localidade(None, "salvador") == ("BA", "salvador")
    with pytest.raises(ValueError, match="UF desconhecida"):
        normalizar_uf("XX")
    with pytest.raises(ValueError, match="Município desconhecido"):
        normalizar_municipio("camacari")
    with pytest.raises(ValueError, match="pertence"):
        resolver_localidade("SP", "salvador")


def test_nome_anotado_so_no_df() -> None:
    assert nome_feriado_nacional_anotado(date(2026, 4, 21), uf="DF").startswith("Tiradentes")
    assert "/" in nome_feriado_nacional_anotado(date(2026, 4, 21), uf="DF")
    assert nome_feriado_nacional_anotado(date(2026, 4, 21), uf="BA") == "Tiradentes"
    assert nome_feriado_local(date(2026, 7, 2), uf="BA") is not None
    assert nome_feriado_local(date(2026, 4, 21), uf="DF") is None


def test_cli_uf_e_municipio(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["feriados", "2026", "--uf", "BA", "--municipio", "feira-de-santana"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "2026-07-02  Independência da Bahia" in saida
    assert "[local]" in saida
    assert "2026-06-24" in saida
    assert "São João" in saida

    codigo = main(["dia-util", "2026-07-02", "--uf", "BA"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "não é dia útil" in saida
    assert "Independência da Bahia" in saida

    codigo = main(["calcular", "-d", "2026-06-19", "-n", "3", "--municipio", "feira-de-santana"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "2026-06-26" in saida


def test_cli_uf_invalida(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["feriados", "2026", "--uf", "XX"])
    err = capsys.readouterr().err
    assert codigo == 2
    assert "erro:" in err
