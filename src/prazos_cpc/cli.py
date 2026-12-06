"""Interface de linha de comando de ``prazos-cpc``."""

from __future__ import annotations

import argparse
import sys
from datetime import date

from prazos_cpc import __version__
from prazos_cpc.calendario import CalendarioForense
from prazos_cpc.feriados import feriados_nacionais
from prazos_cpc.prazos import calcular_prazo


def _data(texto: str) -> date:
    try:
        return date.fromisoformat(texto)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Data inválida {texto!r}. Use o formato AAAA-MM-DD."
        ) from exc


def _montar_analisador() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prazos-cpc",
        description=(
            "Calcula prazos processuais cíveis em dias úteis, segundo o "
            "CPC/2015 (arts. 219, 220 e 224), com recesso forense e feriados "
            "nacionais."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"prazos-cpc {__version__}",
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    calcular = sub.add_parser(
        "calcular",
        help="Calcular o vencimento de um prazo a partir da disponibilização ou da publicação.",
    )
    origem = calcular.add_mutually_exclusive_group(required=True)
    origem.add_argument(
        "-d",
        "--disponibilizacao",
        type=_data,
        help="Data da disponibilização do ato no DJEN (AAAA-MM-DD).",
    )
    origem.add_argument(
        "-p",
        "--publicacao",
        type=_data,
        help="Data de publicação ou intimação já conhecida (AAAA-MM-DD).",
    )
    calcular.add_argument(
        "-n",
        "--dias",
        type=int,
        required=True,
        help="Prazo legal em dias (antes da eventual duplicação).",
    )
    calcular.add_argument(
        "--dobro",
        action="store_true",
        help="Contar o prazo em dobro (arts. 180, 183, 186 ou 229 do CPC).",
    )
    calcular.add_argument(
        "--feriados-locais",
        metavar="ARQUIVO",
        help="Arquivo com feriados locais (uma data ISO por linha).",
    )
    calcular.add_argument(
        "--mostrar-dias",
        action="store_true",
        help="Listar todos os dias úteis contados até o vencimento.",
    )

    feriados = sub.add_parser(
        "feriados",
        help="Listar os feriados nacionais (fixos e móveis) de um ano.",
    )
    feriados.add_argument("ano", type=int, help="Ano civil (ex.: 2026).")

    util = sub.add_parser(
        "dia-util",
        help="Informar se uma data é dia útil para contagem de prazo.",
    )
    util.add_argument("data", type=_data, help="Data no formato AAAA-MM-DD.")
    util.add_argument(
        "--feriados-locais",
        metavar="ARQUIVO",
        help="Arquivo com feriados locais (uma data ISO por linha).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada da CLI. Retorna código de saída no estilo Unix."""
    parser = _montar_analisador()
    args = parser.parse_args(argv)

    if args.comando == "feriados":
        mapa = feriados_nacionais(args.ano)
        for dia, nome in mapa.items():
            print(f"{dia.isoformat()}  {nome}")
        return 0

    if args.comando == "dia-util":
        cal = CalendarioForense(feriados_locais=args.feriados_locais)
        motivo = cal.motivo_nao_util(args.data)
        if motivo is None:
            print(f"{args.data.isoformat()} é dia útil para contagem de prazo.")
            return 0
        print(f"{args.data.isoformat()} não é dia útil: {motivo}.")
        return 0

    try:
        resultado = calcular_prazo(
            args.dias,
            disponibilizacao=args.disponibilizacao,
            publicacao=args.publicacao,
            dobro=args.dobro,
            feriados_locais=args.feriados_locais,
        )
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    print(resultado.descrever())
    if args.mostrar_dias:
        print("Dias úteis contados:")
        for indice, dia in enumerate(resultado.dias_contados, start=1):
            print(f"  {indice:2d}. {dia.isoformat()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
