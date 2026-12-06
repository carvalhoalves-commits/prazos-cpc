"""Testes do cálculo de prazos: DJEN, feriados, recesso e prazo em dobro."""

from __future__ import annotations

from datetime import date

import pytest

from prazos_cpc.prazos import calcular_prazo, data_publicacao, inicio_da_contagem


def test_publicacao_e_o_primeiro_dia_util_apos_a_disponibilizacao() -> None:
    # Disponibilização numa sexta: publicação na segunda seguinte.
    assert data_publicacao(date(2026, 3, 13)) == date(2026, 3, 16)


def test_publicacao_quando_disponibilizacao_ja_e_dia_util() -> None:
    # Disponibilização numa quarta: publicação na quinta.
    assert data_publicacao(date(2026, 3, 11)) == date(2026, 3, 12)


def test_publicacao_pula_feriado() -> None:
    # Disponibilização em 20/04/2026 (segunda). 21/04 é Tiradentes.
    assert data_publicacao(date(2026, 4, 20)) == date(2026, 4, 22)


def test_inicio_e_o_primeiro_dia_util_apos_a_publicacao() -> None:
    assert inicio_da_contagem(date(2026, 3, 16)) == date(2026, 3, 17)


def test_fluxo_completo_disponibilizacao_sexta_prazo_de_cinco_dias() -> None:
    """Disponibilização 13/03/2026 (sex) → pub. 16/03 (seg) → início 17/03 (ter).

    Cinco dias úteis: 17, 18, 19, 20, 23. Vencimento: 23/03/2026 (segunda).
    """
    resultado = calcular_prazo(5, disponibilizacao=date(2026, 3, 13))
    assert resultado.disponibilizacao == date(2026, 3, 13)
    assert resultado.publicacao == date(2026, 3, 16)
    assert resultado.inicio == date(2026, 3, 17)
    assert resultado.vencimento == date(2026, 3, 23)
    assert resultado.dias == 5
    assert resultado.dobro is False
    assert resultado.dias_contados == (
        date(2026, 3, 17),
        date(2026, 3, 18),
        date(2026, 3, 19),
        date(2026, 3, 20),
        date(2026, 3, 23),
    )


def test_calculo_a_partir_da_publicacao_conhecida() -> None:
    resultado = calcular_prazo(5, publicacao=date(2026, 3, 16))
    assert resultado.disponibilizacao is None
    assert resultado.publicacao == date(2026, 3, 16)
    assert resultado.inicio == date(2026, 3, 17)
    assert resultado.vencimento == date(2026, 3, 23)


def test_disponibilizacao_prevalece_sobre_publicacao_informada() -> None:
    resultado = calcular_prazo(
        5,
        disponibilizacao=date(2026, 3, 13),
        publicacao=date(2026, 1, 1),  # deve ser ignorada
    )
    assert resultado.publicacao == date(2026, 3, 16)


def test_prazo_de_quinze_dias_uteis_sem_feriado() -> None:
    # Mesmo marco: início 17/03/2026. 15 dias úteis terminam em 06/04/2026
    # (a Sexta-feira Santa é 03/04/2026 e entra no meio da contagem).
    resultado = calcular_prazo(15, disponibilizacao=date(2026, 3, 13))
    assert resultado.inicio == date(2026, 3, 17)
    # Dias a pular no período: 21-22/03 (fim de semana), 28-29/03 (fim de
    # semana), 03/04 (Sexta-feira Santa), 04-05/04 (sábado e domingo de Páscoa).
    # O 15º dia útil é 07/04/2026 (terça-feira).
    assert resultado.vencimento == date(2026, 4, 7)
    assert date(2026, 4, 3) not in resultado.dias_contados
    assert len(resultado.dias_contados) == 15


def test_prazo_pula_feriado_nacional_no_meio() -> None:
    # Disponibilização 15/04/2026 (quarta) → pub. 16/04 (qui) → início 17/04 (sex).
    # Prazo de 5 dias: 17/04, 20/04, [21/04 Tiradentes], 22/04, 23/04, 24/04.
    resultado = calcular_prazo(5, disponibilizacao=date(2026, 4, 15))
    assert resultado.publicacao == date(2026, 4, 16)
    assert resultado.inicio == date(2026, 4, 17)
    assert date(2026, 4, 21) not in resultado.dias_contados
    assert resultado.vencimento == date(2026, 4, 24)


def test_prazo_em_dobro_dobra_os_dias() -> None:
    simples = calcular_prazo(15, disponibilizacao=date(2026, 3, 13))
    dobro = calcular_prazo(15, disponibilizacao=date(2026, 3, 13), dobro=True)
    assert dobro.dobro is True
    assert dobro.dias == 30
    assert dobro.inicio == simples.inicio
    assert dobro.vencimento > simples.vencimento
    assert len(dobro.dias_contados) == 30


def test_feriado_local_atrasa_o_vencimento() -> None:
    marco = date(2026, 6, 22)  # segunda
    # Sem feriado local: pub. 23/06, início 24/06, 3 dias: 24, 25, 26 → 26/06.
    livre = calcular_prazo(3, disponibilizacao=marco)
    assert livre.inicio == date(2026, 6, 24)
    assert livre.vencimento == date(2026, 6, 26)

    # São João (24/06) como feriado local: pub. 23/06, início 25/06,
    # 3 dias: 25, 26, 29 → 29/06.
    ba = calcular_prazo(3, disponibilizacao=marco, feriados_locais=[date(2026, 6, 24)])
    assert ba.publicacao == date(2026, 6, 23)
    assert ba.inicio == date(2026, 6, 25)
    assert ba.vencimento == date(2026, 6, 29)


def test_prazo_atravessando_o_recesso_forense() -> None:
    """Disponibilização 10/12/2025 (quarta) → pub. 11/12 → início 12/12.

    Prazo de 15 dias úteis: 12/12 a 19/12 somam 6 dias úteis (12, 15, 16,
    17, 18, 19). O recesso vai de 20/12/2025 a 20/01/2026. Os 9 dias
    restantes correm a partir de 21/01/2026 (quarta): 21, 22, 23, 26, 27,
    28, 29, 30 e 02/02. Vencimento: 02/02/2026 (segunda).
    """
    resultado = calcular_prazo(15, disponibilizacao=date(2025, 12, 10))
    assert resultado.publicacao == date(2025, 12, 11)
    assert resultado.inicio == date(2025, 12, 12)
    antes = [d for d in resultado.dias_contados if d <= date(2025, 12, 19)]
    depois = [d for d in resultado.dias_contados if d >= date(2026, 1, 21)]
    assert antes == [
        date(2025, 12, 12),
        date(2025, 12, 15),
        date(2025, 12, 16),
        date(2025, 12, 17),
        date(2025, 12, 18),
        date(2025, 12, 19),
    ]
    assert date(2025, 12, 20) not in resultado.dias_contados
    assert date(2026, 1, 20) not in resultado.dias_contados
    assert depois[0] == date(2026, 1, 21)
    assert resultado.vencimento == date(2026, 2, 2)
    assert len(resultado.dias_contados) == 15


def test_inicio_adiado_quando_cairia_no_recesso() -> None:
    """Disponibilização 18/12/2025 (quinta) → pub. 19/12 (sexta).

    O primeiro dia útil seguinte à publicação seria 20/12, mas esse dia
    já está no recesso. O início e o vencimento ficam após 20/01.
    """
    resultado = calcular_prazo(5, disponibilizacao=date(2025, 12, 18))
    assert resultado.publicacao == date(2025, 12, 19)
    assert resultado.inicio == date(2026, 1, 21)
    assert resultado.vencimento == date(2026, 1, 27)
    assert all(d >= date(2026, 1, 21) for d in resultado.dias_contados)


def test_publicacao_adiada_quando_cairia_no_recesso() -> None:
    """Disponibilização 19/12/2025 (sexta): o próximo dia útil é 21/01/2026."""
    resultado = calcular_prazo(5, disponibilizacao=date(2025, 12, 19))
    assert resultado.publicacao == date(2026, 1, 21)
    assert resultado.inicio == date(2026, 1, 22)
    assert resultado.vencimento == date(2026, 1, 28)


def test_disponibilizacao_durante_o_recesso() -> None:
    resultado = calcular_prazo(5, disponibilizacao=date(2026, 1, 5))
    assert resultado.publicacao == date(2026, 1, 21)
    assert resultado.inicio == date(2026, 1, 22)
    assert resultado.vencimento == date(2026, 1, 28)


def test_recesso_em_virada_de_ano() -> None:
    # Um dia útil imediatamente antes e imediatamente depois do recesso.
    resultado = calcular_prazo(2, publicacao=date(2025, 12, 19))
    assert resultado.inicio == date(2026, 1, 21)
    assert resultado.vencimento == date(2026, 1, 22)


def test_exige_marco_inicial() -> None:
    with pytest.raises(ValueError, match="disponibilização"):
        calcular_prazo(5)


def test_rejeita_prazo_nao_positivo() -> None:
    with pytest.raises(ValueError, match="pelo menos 1"):
        calcular_prazo(0, disponibilizacao=date(2026, 3, 13))
    with pytest.raises(ValueError, match="pelo menos 1"):
        calcular_prazo(-15, disponibilizacao=date(2026, 3, 13))


def test_descrever_contem_os_marcos() -> None:
    texto = calcular_prazo(5, disponibilizacao=date(2026, 3, 13)).descrever()
    assert "2026-03-13" in texto
    assert "2026-03-16" in texto
    assert "2026-03-17" in texto
    assert "2026-03-23" in texto
    assert "5 dias úteis" in texto


def test_descrever_menciona_prazo_em_dobro() -> None:
    texto = calcular_prazo(15, disponibilizacao=date(2026, 3, 13), dobro=True).descrever()
    assert "em dobro" in texto
    assert "30 dia" in texto
