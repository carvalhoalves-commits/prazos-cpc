"""Feriados estaduais e municipais de inclusão optativa.

A tabela só entra na contagem quando o usuário informa a UF e, se quiser,
o município (--uf, --municipio). Reúne apenas datas com base legal
conhecida e relevante para a suspensão de prazos. Pontos facultativos e
datas com citação incerta ficam de fora.

A Fundação de Brasília coincide com Tiradentes (21 de abril), já feriado
nacional: a data não é contada duas vezes; quando a UF é o DF, o nome do
feriado nacional é anotado.

Fontes consultadas para Bahia, Feira de Santana, Salvador e DF incluem a
Constituição do Estado da Bahia (1989), a Lei Municipal n. 851/1978 de
Feira de Santana, a Lei Municipal n. 1.997/1967 de Salvador, o anexo de
feriados municipais do Tribunal de Justiça da Bahia e a Lei Distrital
n. 963/1995.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from prazos_cpc.feriados import nome_feriado_nacional

# Slug do município -> (UF, nome oficial)
MUNICIPIOS: dict[str, tuple[str, str]] = {
    "feira-de-santana": ("BA", "Feira de Santana"),
    "salvador": ("BA", "Salvador"),
    "brasilia": ("DF", "Brasília"),
}

NOMES_UF: dict[str, str] = {
    "AL": "Alagoas",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "MA": "Maranhão",
    "PA": "Pará",
    "PB": "Paraíba",
    "PE": "Pernambuco",
    "RJ": "Rio de Janeiro",
    "RS": "Rio Grande do Sul",
    "SE": "Sergipe",
    "SP": "São Paulo",
}


@dataclass(frozen=True)
class FeriadoRecorrente:
    """Feriado local de data fixa, com o fundamento da inclusão."""

    mes: int
    dia: int
    nome: str
    fundamento: str
    ja_nacional: bool = False


# Feriados estaduais (e do DF) em que a condição de feriado é consolidada.
_ESTADUAIS: dict[str, tuple[FeriadoRecorrente, ...]] = {
    "AL": (
        FeriadoRecorrente(9, 16, "Emancipação política de Alagoas", "feriado estadual de Alagoas"),
    ),
    "AM": (
        FeriadoRecorrente(
            9, 5, "Elevação do Amazonas à categoria de província", "feriado estadual do Amazonas"
        ),
    ),
    "BA": (
        FeriadoRecorrente(
            7,
            2,
            "Independência da Bahia (Data Magna)",
            "Constituição do Estado da Bahia, de 5 de outubro de 1989",
        ),
    ),
    "CE": (
        FeriadoRecorrente(3, 25, "Data Magna do Ceará", "feriado estadual do Ceará"),
    ),
    "DF": (
        FeriadoRecorrente(
            4,
            21,
            "Fundação de Brasília",
            "coincide com Tiradentes, já feriado nacional (Lei n. 10.607/2002)",
            ja_nacional=True,
        ),
        FeriadoRecorrente(
            11, 30, "Dia do Evangélico", "Lei Distrital n. 963/1995"
        ),
    ),
    "MA": (
        FeriadoRecorrente(
            7, 28, "Adesão do Maranhão à Independência", "feriado estadual do Maranhão"
        ),
    ),
    "PA": (
        FeriadoRecorrente(
            8, 15, "Adesão do Pará à Independência", "feriado estadual do Pará"
        ),
    ),
    "PB": (
        FeriadoRecorrente(8, 5, "Emancipação política da Paraíba", "feriado estadual da Paraíba"),
    ),
    "PE": (
        FeriadoRecorrente(
            3,
            6,
            "Data Magna de Pernambuco (Revolução Pernambucana)",
            "feriado estadual de Pernambuco",
        ),
    ),
    "RJ": (
        FeriadoRecorrente(4, 23, "São Jorge", "feriado estadual do Rio de Janeiro"),
    ),
    "RS": (
        FeriadoRecorrente(
            9, 20, "Revolução Farroupilha", "feriado estadual do Rio Grande do Sul"
        ),
    ),
    "SE": (
        FeriadoRecorrente(7, 8, "Emancipação política de Sergipe", "feriado estadual de Sergipe"),
    ),
    "SP": (
        FeriadoRecorrente(
            7, 9, "Revolução Constitucionalista de 1932", "feriado estadual de São Paulo"
        ),
    ),
}

# Feriados municipais confirmados para suspensão de prazo (ou lei municipal expressa).
_MUNICIPAIS: dict[tuple[str, str], tuple[FeriadoRecorrente, ...]] = {
    ("BA", "feira-de-santana"): (
        FeriadoRecorrente(
            6, 24, "São João", "Lei Municipal n. 851, de 23 de outubro de 1978, de Feira de Santana"
        ),
        FeriadoRecorrente(
            7,
            26,
            "Senhora Santana (padroeira)",
            "Lei Municipal n. 851, de 23 de outubro de 1978, de Feira de Santana",
        ),
    ),
    ("BA", "salvador"): (
        FeriadoRecorrente(
            6, 24, "São João", "Lei Municipal n. 1.997, de 21 de junho de 1967, de Salvador"
        ),
        FeriadoRecorrente(
            12,
            8,
            "Nossa Senhora da Conceição",
            "feriado municipal de Salvador, conforme a relação oficial de feriados locais do TJBA",
        ),
    ),
    ("DF", "brasilia"): (),
}


def normalizar_uf(uf: str | None) -> str | None:
    """Devolve a sigla da UF em maiúsculas, ou None se omitida."""
    if uf is None:
        return None
    sigla = uf.strip().upper()
    if not sigla:
        return None
    if sigla not in NOMES_UF and sigla not in _ESTADUAIS:
        conhecidas = ", ".join(sorted(NOMES_UF))
        raise ValueError(f"UF desconhecida: {uf!r}. Use uma destas: {conhecidas}.")
    return sigla


def normalizar_municipio(municipio: str | None) -> str | None:
    """Devolve o slug do município, ou None se omitido."""
    if municipio is None:
        return None
    bruto = municipio.strip()
    if not bruto:
        return None
    slug = (
        bruto.lower()
        .replace("á", "a")
        .replace("à", "a")
        .replace("â", "a")
        .replace("ã", "a")
        .replace("é", "e")
        .replace("ê", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ô", "o")
        .replace("õ", "o")
        .replace("ú", "u")
        .replace("ü", "u")
        .replace("ç", "c")
        .replace("_", "-")
        .replace(" ", "-")
    )
    slug = "-".join(p for p in slug.split("-") if p)
    if slug not in MUNICIPIOS:
        conhecidos = ", ".join(sorted(MUNICIPIOS))
        raise ValueError(
            f"Município desconhecido: {municipio!r}. "
            f"Há tabela embutida para: {conhecidos}."
        )
    return slug


def resolver_localidade(
    uf: str | None = None,
    municipio: str | None = None,
) -> tuple[str | None, str | None]:
    """Normaliza UF e município, inferindo a UF quando só o município é informado."""
    slug = normalizar_municipio(municipio)
    sigla = normalizar_uf(uf)
    if slug and sigla is None:
        sigla = MUNICIPIOS[slug][0]
    if slug and sigla and MUNICIPIOS[slug][0] != sigla:
        nome = MUNICIPIOS[slug][1]
        raise ValueError(
            f"O município {nome} pertence à UF {MUNICIPIOS[slug][0]}, não a {sigla}."
        )
    return sigla, slug


def _data(ano: int, item: FeriadoRecorrente) -> date:
    return date(ano, item.mes, item.dia)


def _itens(uf: str | None, municipio: str | None) -> tuple[FeriadoRecorrente, ...]:
    sigla, slug = resolver_localidade(uf, municipio)
    itens: list[FeriadoRecorrente] = []
    if sigla and sigla in _ESTADUAIS:
        itens.extend(_ESTADUAIS[sigla])
    if sigla and slug and (sigla, slug) in _MUNICIPAIS:
        itens.extend(_MUNICIPAIS[(sigla, slug)])
    return tuple(itens)


def feriados_locais_embutidos(
    ano: int,
    *,
    uf: str | None = None,
    municipio: str | None = None,
    incluir_ja_nacionais: bool = False,
) -> dict[date, str]:
    """Mapa data → nome dos feriados locais embutidos para o ano.

    Por padrão omite datas que já são feriado nacional (ex.: 21 de abril no DF),
    para não contar o mesmo dia duas vezes.
    """
    if ano < 1:
        raise ValueError(f"Ano inválido: {ano}.")
    resultado: dict[date, str] = {}
    for item in _itens(uf, municipio):
        if item.ja_nacional and not incluir_ja_nacionais:
            continue
        resultado[_data(ano, item)] = item.nome
    return dict(sorted(resultado.items()))


def nome_feriado_local(
    dia: date,
    *,
    uf: str | None = None,
    municipio: str | None = None,
) -> str | None:
    """Nome do feriado local embutido na data, se houver (e não for só anotação nacional)."""
    for item in _itens(uf, municipio):
        if item.ja_nacional:
            continue
        if dia.month == item.mes and dia.day == item.dia:
            return item.nome
    return None


def nome_feriado_nacional_anotado(
    dia: date,
    *,
    uf: str | None = None,
    municipio: str | None = None,
) -> str | None:
    """Nome do feriado nacional, com anotação local quando couber (DF, 21 de abril)."""
    base = nome_feriado_nacional(dia)
    if base is None:
        return None
    sigla, _slug = resolver_localidade(uf, municipio)
    if sigla == "DF" and dia.month == 4 and dia.day == 21:
        return "Tiradentes / Fundação de Brasília"
    return base


def municipios_da_uf(uf: str | None) -> list[tuple[str, str]]:
    """Lista (slug, nome) dos municípios com tabela na UF, ordenada pelo nome."""
    sigla = normalizar_uf(uf)
    if sigla is None:
        pares = list(MUNICIPIOS.items())
    else:
        pares = [(slug, dados) for slug, dados in MUNICIPIOS.items() if dados[0] == sigla]
    return sorted(((slug, nome) for slug, (_uf, nome) in pares), key=lambda item: item[1])
