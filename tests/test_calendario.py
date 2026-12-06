"""Testes do calendário forense: fins de semana, feriados e recesso."""

from __future__ import annotations

from datetime import date

import pytest

from prazos_cpc.calendario import CalendarioForense


@pytest.fixture
def cal() -> CalendarioForense:
    return CalendarioForense()


def test_fim_de_semana_nao_e_dia_util(cal: CalendarioForense) -> None:
    sabado = date(2026, 3, 14)
    domingo = date(2026, 3, 15)
    assert cal.eh_fim_de_semana(sabado)
    assert cal.eh_fim_de_semana(domingo)
    assert not cal.eh_dia_util(sabado)
    assert not cal.eh_dia_util(domingo)
    assert "sábado" in (cal.motivo_nao_util(sabado) or "")
    assert "domingo" in (cal.motivo_nao_util(domingo) or "")


def test_sexta_e_segunda_sao_uteis_sem_feriado(cal: CalendarioForense) -> None:
    assert cal.eh_dia_util(date(2026, 3, 13))  # sexta
    assert cal.eh_dia_util(date(2026, 3, 16))  # segunda


def test_feriado_nacional_nao_e_dia_util(cal: CalendarioForense) -> None:
    # 7 de setembro de 2026 cai numa segunda-feira.
    assert date(2026, 9, 7).weekday() == 0
    assert not cal.eh_dia_util(date(2026, 9, 7))
    assert "Independência" in (cal.motivo_nao_util(date(2026, 9, 7)) or "")


def test_carnaval_e_sexta_santa_nao_sao_uteis(cal: CalendarioForense) -> None:
    assert not cal.eh_dia_util(date(2026, 2, 16))
    assert not cal.eh_dia_util(date(2026, 2, 17))
    assert not cal.eh_dia_util(date(2026, 4, 3))


def test_recesso_inclui_limites_20_dez_e_20_jan(cal: CalendarioForense) -> None:
    assert cal.em_recesso(date(2025, 12, 20))
    assert cal.em_recesso(date(2025, 12, 25))
    assert cal.em_recesso(date(2026, 1, 1))
    assert cal.em_recesso(date(2026, 1, 20))
    assert not cal.em_recesso(date(2025, 12, 19))
    assert not cal.em_recesso(date(2026, 1, 21))
    assert not cal.eh_dia_util(date(2025, 12, 20))  # sábado, e recesso
    # 20/01/2026 é terça-feira, mas está no recesso.
    assert date(2026, 1, 20).weekday() == 1
    assert not cal.eh_dia_util(date(2026, 1, 20))
    assert "recesso" in (cal.motivo_nao_util(date(2026, 1, 20)) or "")


def test_dia_21_de_janeiro_e_util_se_nao_for_fim_de_semana(cal: CalendarioForense) -> None:
    # 21/01/2026 é quarta-feira.
    assert date(2026, 1, 21).weekday() == 2
    assert cal.eh_dia_util(date(2026, 1, 21))


def test_proximo_dia_util_pula_fim_de_semana(cal: CalendarioForense) -> None:
    assert cal.proximo_dia_util(date(2026, 3, 13)) == date(2026, 3, 16)  # sex → seg


def test_proximo_dia_util_pula_feriado() -> None:
    cal = CalendarioForense()
    # 20/04/2026 (segunda) é véspera de Tiradentes (21/04, terça).
    assert cal.proximo_dia_util(date(2026, 4, 20)) == date(2026, 4, 22)


def test_proximo_dia_util_atravessa_recesso(cal: CalendarioForense) -> None:
    # 19/12/2025 é sexta-feira. O próximo dia útil é 21/01/2026 (quarta).
    assert date(2025, 12, 19).weekday() == 4
    assert cal.proximo_dia_util(date(2025, 12, 19)) == date(2026, 1, 21)


def test_feriado_local_remove_dia_util() -> None:
    # 24/06/2026 é quarta-feira (São João, comum na Bahia).
    assert date(2026, 6, 24).weekday() == 2
    livre = CalendarioForense()
    assert livre.eh_dia_util(date(2026, 6, 24))
    ba = CalendarioForense(feriados_locais=[date(2026, 6, 24)])
    assert not ba.eh_dia_util(date(2026, 6, 24))
    assert ba.proximo_dia_util(date(2026, 6, 23)) == date(2026, 6, 25)


def test_adicionar_dias_uteis_conta_o_inicio(cal: CalendarioForense) -> None:
    # 16/03/2026, segunda. 5 dias úteis: 16, 17, 18, 19, 20 → 20/03.
    assert cal.adicionar_dias_uteis(date(2026, 3, 16), 5) == date(2026, 3, 20)


def test_adicionar_dias_uteis_pula_fim_de_semana(cal: CalendarioForense) -> None:
    # A partir de 18/03/2026 (quarta), 5 dias: 18, 19, 20, 23, 24 → 24/03.
    assert cal.adicionar_dias_uteis(date(2026, 3, 18), 5) == date(2026, 3, 24)


def test_adicionar_dias_uteis_rejeita_zero_ou_negativo(cal: CalendarioForense) -> None:
    with pytest.raises(ValueError):
        cal.adicionar_dias_uteis(date(2026, 3, 16), 0)
    with pytest.raises(ValueError):
        cal.adicionar_dias_uteis(date(2026, 3, 16), -1)


def test_listar_dias_uteis(cal: CalendarioForense) -> None:
    dias = cal.listar_dias_uteis(date(2026, 3, 18), 5)
    assert dias == [
        date(2026, 3, 18),
        date(2026, 3, 19),
        date(2026, 3, 20),
        date(2026, 3, 23),
        date(2026, 3, 24),
    ]
