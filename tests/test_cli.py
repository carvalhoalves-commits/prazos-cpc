"""Testes da interface de linha de comando."""

from __future__ import annotations

from pathlib import Path

import pytest

from prazos_cpc.cli import main


def test_calcular_por_disponibilizacao(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["calcular", "-d", "2026-03-13", "-n", "5"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "2026-03-13" in saida
    assert "2026-03-16" in saida
    assert "2026-03-17" in saida
    assert "2026-03-23" in saida


def test_calcular_por_publicacao_com_dias_listados(
    capsys: pytest.CaptureFixture[str],
) -> None:
    codigo = main(["calcular", "-p", "2026-03-16", "-n", "5", "--mostrar-dias"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "Dias úteis contados:" in saida
    assert "1. 2026-03-17" in saida
    assert "5. 2026-03-23" in saida


def test_calcular_com_dobro(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["calcular", "-d", "2026-03-13", "-n", "15", "--dobro"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "em dobro" in saida
    assert "30 dia" in saida


def test_calcular_com_feriados_locais(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    arquivo = tmp_path / "locais.txt"
    arquivo.write_text("2026-06-24\n", encoding="utf-8")
    codigo = main(
        [
            "calcular",
            "-d",
            "2026-06-22",
            "-n",
            "3",
            "--feriados-locais",
            str(arquivo),
        ]
    )
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "2026-06-29" in saida


def test_calcular_rejeita_dias_invalidos(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["calcular", "-d", "2026-03-13", "-n", "0"])
    err = capsys.readouterr().err
    assert codigo == 2
    assert "erro:" in err


def test_feriados_lista_ano(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["feriados", "2026"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "2026-01-01  Confraternização Universal" in saida
    assert "2026-02-16  Segunda-feira de Carnaval" in saida
    assert "2026-04-03  Sexta-feira Santa" in saida
    assert "2026-11-20  Dia Nacional de Zumbi e da Consciência Negra" in saida


def test_dia_util_positivo(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["dia-util", "2026-03-16"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "é dia útil" in saida


def test_dia_util_recesso(capsys: pytest.CaptureFixture[str]) -> None:
    codigo = main(["dia-util", "2026-01-20"])
    saida = capsys.readouterr().out
    assert codigo == 0
    assert "não é dia útil" in saida
    assert "recesso" in saida


def test_data_invalida_na_cli() -> None:
    with pytest.raises(SystemExit):
        main(["calcular", "-d", "13/03/2026", "-n", "5"])
