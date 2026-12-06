# prazos-cpc

[![CI](https://github.com/carvalhoalves-commits/prazos-cpc/actions/workflows/ci.yml/badge.svg)](https://github.com/carvalhoalves-commits/prazos-cpc/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.9%2B-blue) [![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE) ![Built with Grok](https://img.shields.io/badge/built%20with-Grok%20(xAI)-black)

**Brazilian civil-procedure deadline calculator (CPC/2015), as a zero-dependency Python library, a CLI and a static web app.**

**▶ Try it in the browser: https://carvalhoalves-commits.github.io/prazos-cpc/**

![Web calculator: 15 business days from a DJEN publication on 4 Dec 2026, crossing the forensic recess, due 28 Jan 2027](docs/img/web-calculator.png)

### The problem
In Brazil, missing a procedural deadline by one day can lose a case. Deadlines run in **business days only** (art. 219), start on the business day *after* publication in the electronic court gazette (DJEN, art. 224), are **suspended during the forensic recess** (20 Dec–20 Jan, art. 220), skip national, state and municipal holidays (including movable ones computed from Easter), and may be doubled for certain parties. Lawyers still count this by hand on paper calendars.

### What it does
- Computes publication date, start of the count and due date, listing every day counted or skipped and why.
- Built-in national holidays plus an optional table of state/municipal holidays (e.g. Bahia, Feira de Santana, Salvador, Federal District); extra local dates can be added.
- Same rules in Python and JavaScript; a parity test checks the web app against the Python library on hundreds of cases.
- It is the deadline engine reused by [`intimacoes-grok`](https://github.com/carvalhoalves-commits/intimacoes-grok), which reads court notices with the Grok API.

### Quickstart
```bash
git clone https://github.com/carvalhoalves-commits/prazos-cpc.git && cd prazos-cpc
python -m pip install -e ".[dev]"
prazos-cpc calcular -d 2026-12-04 -n 15 --mostrar-dias   # 15 business days from DJEN availability
python -m pytest -q && node tests/test_web.js    # 71 Python tests + 347 web parity checks
```

### Built with Grok
Designed, coded, tested and documented together with Grok (Grok Bot). The optional state/municipal holiday table was added after a suggestion from **@grok** on X.

> Helper tool for lawyers and students; always check the court's own calendar. Full documentation in Portuguese below.

---

## Português

Biblioteca e ferramenta de linha de comando em Python 3 para calcular prazos processuais cíveis em dias úteis, segundo o Código de Processo Civil de 2015.

Não tem dependências externas de execução: basta o Python 3.9 ou superior.

**Use no navegador: https://carvalhoalves-commits.github.io/prazos-cpc/**


## O que faz

A partir da data de **disponibilização** do ato no DJEN (ou da **publicação/intimação** já conhecida) e do número de dias do prazo, o programa informa:

- a data de publicação (primeiro dia útil seguinte ao da disponibilização);
- o início da contagem (primeiro dia útil seguinte ao da publicação);
- o vencimento, já em dias úteis;
- opcionalmente, a lista de todos os dias úteis contados.

Também permite listar os feriados de um ano (nacionais e, se informados, os locais embutidos) e consultar se uma data é dia útil para fins de prazo.

## Base legal

As regras implementadas são estas:

- **Art. 219 do CPC**: na contagem de prazo em dias, computam-se somente os dias úteis.
- **Art. 220 do CPC**: o curso do prazo fica suspenso entre **20 de dezembro e 20 de janeiro**, inclusive (recesso forense). Nesta biblioteca, os dias de recesso também não servem como data de publicação nem como início da contagem.
- **Art. 224, *caput*, do CPC**: o prazo é contado excluindo o dia do começo e incluindo o do vencimento. O dia do começo é o da publicação ou intimação; o primeiro dia útil seguinte já entra como dia 1.
- **Art. 224, § 2º**: considera-se data de publicação o primeiro dia útil seguinte ao da disponibilização da informação no Diário da Justiça eletrônico.
- **Art. 224, § 3º**: a contagem do prazo tem início no primeiro dia útil que seguir ao da publicação.
- **Arts. 180, 183, 186 e 229**: opção de **prazo em dobro** (Ministério Público, Fazenda Pública, Defensoria Pública e, nos limites legais, litisconsortes com procuradores de escritórios distintos). No processo eletrônico, o art. 229, § 2º, afasta o prazo em dobro do art. 229. A flag `--dobro` apenas dobra os dias informados; cabe a quem usa o programa verificar se a hipótese legal se aplica ao caso.

### Dias que não são contados

Não são dias úteis, para os efeitos desta biblioteca:

- sábados e domingos;
- feriados nacionais fixos (1º de janeiro, Tiradentes, 1º de maio, 7 de setembro, 12 de outubro, 2 e 15 de novembro, 25 de dezembro e, a partir de 2024, o Dia Nacional de Zumbi e da Consciência Negra, em 20 de novembro, nos termos da Lei n. 14.759/2023);
- feriados móveis calculados a partir da Páscoa: segunda e terça de Carnaval, Sexta-feira Santa e Corpus Christi (estes, ainda quando não sejam feriado nacional formal, costumam ser de recesso ou sem expediente forense);
- o recesso forense de 20 de dezembro a 20 de janeiro, inclusive;
- feriados estaduais e alguns municipais da **tabela embutida**, se o usuário informar a UF e, se for o caso, o município (`--uf BA --municipio feira-de-santana`);
- demais feriados municipais, estaduais sem tabela ou pontos facultativos do tribunal, **se informados** pelo usuário (arquivo ou lista de datas).

A tabela embutida é optativa e só contém datas com base legal conhecida. Na Bahia, inclui o 2 de julho (Independência da Bahia, Constituição estadual de 1989). No Distrito Federal, o 21 de abril já é Tiradentes (feriado nacional) e também Fundação de Brasília — a data não é contada duas vezes; em 30 de novembro entra o Dia do Evangélico (Lei Distrital n. 963/1995). Em Feira de Santana, entram 24 de junho (São João) e 26 de julho (Senhora Santana), nos termos da Lei Municipal n. 851/1978. Em Salvador, entram 24 de junho (São João, Lei Municipal n. 1.997/1967) e 8 de dezembro (Nossa Senhora da Conceição), conforme a relação oficial de feriados locais do TJBA. Outros feriados estaduais consolidados (por exemplo, 9 de julho em São Paulo e 20 de setembro no Rio Grande do Sul) também estão na tabela.

Pontos facultativos e feriados locais **fora da tabela** não são excluídos automaticamente.

## Instalação

```bash
git clone https://github.com/carvalhoalves-commits/prazos-cpc.git
cd prazos-cpc
python -m pip install -e ".[dev]"
```

Ou, sem instalar, a partir da raiz do repositório:

```bash
PYTHONPATH=src python -m prazos_cpc calcular -d 2026-03-13 -n 15
```

## Uso no navegador

A calculadora web está em [carvalhoalves-commits.github.io/prazos-cpc](https://carvalhoalves-commits.github.io/prazos-cpc/). É uma página única, sem instalação, que aplica as mesmas regras desta biblioteca: informe a data de disponibilização no DJEN (ou a da intimação direta), o número de dias, se o prazo corre em dobro, a UF e o município (quando constarem da tabela embutida) e, se for o caso, feriados locais extras. O resultado traz a data de publicação, o início da contagem, o vencimento e a lista dia a dia dos dias computados e dos que foram pulados, com o motivo.

## Uso na linha de comando

```bash
# Prazo de 15 dias úteis a partir da disponibilização no DJEN
prazos-cpc calcular --disponibilizacao 2026-03-13 --dias 15

# Mesma coisa, com as formas curtas
prazos-cpc calcular -d 2026-03-13 -n 15

# Quando a data de publicação ou intimação já é conhecida
prazos-cpc calcular --publicacao 2026-03-16 --dias 15

# Prazo em dobro e listagem dos dias contados
prazos-cpc calcular -d 2026-03-13 -n 15 --dobro --mostrar-dias

# Feriados da tabela embutida (UF e, se quiser, município)
prazos-cpc calcular -d 2026-06-19 -n 15 --uf BA --municipio feira-de-santana

# Feriados municipais ou estaduais extras (uma data ISO por linha, no arquivo)
prazos-cpc calcular -d 2026-06-22 -n 15 --feriados-locais feriados-locais.txt

# Feriados nacionais de um ano, ou nacionais + locais embutidos
prazos-cpc feriados 2026
prazos-cpc feriados 2026 --uf BA --municipio salvador

# Consultar se uma data é dia útil para prazo
prazos-cpc dia-util 2026-07-02 --uf BA
```

Exemplo de saída:

```
Disponibilização no DJEN: 2026-03-13
Publicação/intimação:     2026-03-16
Início da contagem:       2026-03-17
Vencimento:               2026-04-07
Prazo:                    15 dias úteis (15 dia(s) útil(eis) contado(s))
```

O arquivo de feriados locais aceita uma data por linha no formato `AAAA-MM-DD`. Linhas vazias e linhas iniciadas por `#` são ignoradas; também se admite um comentário após a data.

## Uso como biblioteca

```python
from datetime import date
from prazos_cpc import calcular_prazo, CalendarioForense, feriados_nacionais, feriados_locais_embutidos

resultado = calcular_prazo(
    15,
    disponibilizacao=date(2026, 3, 13),
)

print(resultado.publicacao)    # 2026-03-16
print(resultado.inicio)        # 2026-03-17
print(resultado.vencimento)    # 2026-04-07
print(resultado.descrever())

# Tabela embutida: Independência da Bahia e feriados de Feira de Santana
resultado_ba = calcular_prazo(
    15,
    disponibilizacao=date(2026, 6, 19),
    uf="BA",
    municipio="feira-de-santana",
)

calendario = CalendarioForense(uf="BA", municipio="feira-de-santana")
assert not calendario.eh_dia_util(date(2026, 7, 2))
assert not calendario.eh_dia_util(date(2026, 6, 24))

# Ainda é possível informar datas avulsas (arquivo ou lista)
calendario_extra = CalendarioForense(feriados_locais=[date(2026, 6, 24)])
assert not calendario_extra.eh_dia_util(date(2026, 6, 24))

for dia, nome in feriados_locais_embutidos(2026, uf="BA").items():
    print(dia, nome)

for dia, nome in feriados_nacionais(2026).items():
    print(dia, nome)
```

## Testes

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Para conferir se a calculadora web reproduz exatamente a biblioteca Python (é preciso ter o Node.js):

```bash
node tests/test_web.js
```

## Aviso

Esta ferramenta é um auxílio à conferência de prazos. **Não substitui** a consulta ao calendário oficial do tribunal, à legislação específica, aos feriados locais, aos comunicados de suspensão de prazo e à análise do caso concreto (inclusive quanto à incidência de prazo em dobro e ao regime do processo eletrônico). O uso é por conta e responsabilidade de quem calcula. Erros de programação, premissas interpretativas e peculiaridades de cada juízo podem alterar o vencimento.

## Feito com Grok

Este projeto foi desenvolvido com a ajuda do Grok (assistente Grok Bot). A concepção da biblioteca, as regras do CPC/2015 aplicadas à contagem, os testes e a documentação foram elaborados em colaboração com o assistente. A tabela embutida de feriados locais foi acrescentada a partir de sugestão do @grok. A revisão jurídica do resultado, antes de qualquer uso profissional, permanece com o advogado que o utiliza.

Um texto curto sobre o uso de assistentes de inteligência artificial na organização de um gabinete de advocacia está em [`docs/gabinete-com-ia.md`](docs/gabinete-com-ia.md).

## Licença

[MIT](LICENSE) © 2026 Rafael Carvalho-Alves
