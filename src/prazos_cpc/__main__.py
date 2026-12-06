"""Permite executar o pacote com ``python -m prazos_cpc``."""

from __future__ import annotations

import sys

from prazos_cpc.cli import main

if __name__ == "__main__":
    sys.exit(main())
