#!/usr/bin/env node
/* Conferência da calculadora web (docs/prazos.js) com a biblioteca Python. */
"use strict";

const path = require("path");
const { execFileSync } = require("child_process");

const ROOT = path.resolve(__dirname, "..");
const P = require(path.join(ROOT, "docs", "prazos.js"));

let passed = 0;
let failed = 0;

function ident(v) {
  return JSON.stringify(v);
}

function eq(nome, obtido, esperado) {
  const a = ident(obtido);
  const b = ident(esperado);
  if (a === b) {
    passed += 1;
    return;
  }
  failed += 1;
  console.error("FAIL " + nome);
  console.error("  obtido:   " + a);
  console.error("  esperado: " + b);
}

function ok(nome, condicao) {
  if (condicao) {
    passed += 1;
    return;
  }
  failed += 1;
  console.error("FAIL " + nome);
}

function throwsMatch(nome, fn, trecho) {
  try {
    fn();
    failed += 1;
    console.error("FAIL " + nome + " (não lançou)");
  } catch (err) {
    if (String(err.message).indexOf(trecho) !== -1) {
      passed += 1;
    } else {
      failed += 1;
      console.error(
        "FAIL " + nome + " (mensagem: " + JSON.stringify(err.message) + ")"
      );
    }
  }
}

/* ---------- Páscoa e feriados ---------- */

const PASCOAS = {
  2020: "2020-04-12",
  2021: "2021-04-04",
  2022: "2022-04-17",
  2023: "2023-04-09",
  2024: "2024-03-31",
  2025: "2025-04-20",
  2026: "2026-04-05",
  2027: "2027-03-28",
  2028: "2028-04-16",
};

Object.keys(PASCOAS).forEach(function (ano) {
  eq("pascoa " + ano, P.pascoa(+ano), PASCOAS[ano]);
});

throwsMatch("pascoa rejeita 1582", function () {
  P.pascoa(1582);
}, "1583");

const moveis2024 = P.feriadosMoveis(2024);
eq("carnaval seg 2024", moveis2024["2024-02-12"], "Segunda-feira de Carnaval");
eq("carnaval ter 2024", moveis2024["2024-02-13"], "Terça-feira de Carnaval");
eq("sexta santa 2024", moveis2024["2024-03-29"], "Sexta-feira Santa");
eq("corpus 2024", moveis2024["2024-05-30"], "Corpus Christi");

const moveis2026 = P.feriadosMoveis(2026);
ok("carnaval 2026-02-16", !!moveis2026["2026-02-16"]);
ok("carnaval 2026-02-17", !!moveis2026["2026-02-17"]);
ok("sexta santa 2026-04-03", !!moveis2026["2026-04-03"]);
ok("corpus 2026-06-04", !!moveis2026["2026-06-04"]);

const mapa2026 = P.feriadosNacionais(2026);
eq("1º jan", mapa2026["2026-01-01"], "Confraternização Universal");
eq("tiradentes", mapa2026["2026-04-21"], "Tiradentes");
eq("trabalho", mapa2026["2026-05-01"], "Dia do Trabalho");
eq("independência", mapa2026["2026-09-07"], "Independência do Brasil");
eq("aparecida", mapa2026["2026-10-12"], "Nossa Senhora Aparecida");
eq("finados", mapa2026["2026-11-02"], "Finados");
eq("proclamação", mapa2026["2026-11-15"], "Proclamação da República");
eq("natal", mapa2026["2026-12-25"], "Natal");

ok(
  "consciência negra ausente em 2023",
  !Object.prototype.hasOwnProperty.call(P.feriadosNacionais(2023), "2023-11-20")
);
ok(
  "consciência negra em 2024",
  String(P.feriadosNacionais(2024)["2024-11-20"]).indexOf("Zumbi") !== -1
);
ok(
  "consciência negra em 2026",
  Object.prototype.hasOwnProperty.call(P.feriadosNacionais(2026), "2026-11-20")
);

eq(
  "nome feriado 7/9",
  P.nomeFeriadoNacional("2026-09-07"),
  "Independência do Brasil"
);
eq("nome feriado 8/9", P.nomeFeriadoNacional("2026-09-08"), null);

eq(
  "feriados locais iterável",
  P.analisarFeriadosLocais(["2026-06-24", "2026-12-08"]),
  ["2026-06-24", "2026-12-08"]
);

eq(
  "feriados locais texto",
  P.analisarFeriadosLocais(
    "# Feriados municipais de exemplo\n" +
      "2026-06-24  São João\n" +
      "2026-12-08# Nossa Senhora da Conceição\n" +
      "\n" +
      "2026-07-02\n"
  ),
  ["2026-06-24", "2026-07-02", "2026-12-08"]
);

eq(
  "feriados locais DD/MM/AAAA",
  P.analisarFeriadosLocais("24/06/2026 São João\n08/12/2026"),
  ["2026-06-24", "2026-12-08"]
);

throwsMatch("feriados locais rejeita linha inválida", function () {
  P.analisarFeriadosLocais("24-06-2026\n");
}, "linha 1");

/* ---------- Calendário ---------- */

const cal = new P.CalendarioForense();

ok("sábado não é útil", cal.ehFimDeSemana("2026-03-14") && !cal.ehDiaUtil("2026-03-14"));
ok("domingo não é útil", cal.ehFimDeSemana("2026-03-15") && !cal.ehDiaUtil("2026-03-15"));
ok("motivo sábado", (cal.motivoNaoUtil("2026-03-14") || "").indexOf("sábado") !== -1);
ok("motivo domingo", (cal.motivoNaoUtil("2026-03-15") || "").indexOf("domingo") !== -1);
ok("sexta útil", cal.ehDiaUtil("2026-03-13"));
ok("segunda útil", cal.ehDiaUtil("2026-03-16"));
ok("7/9/2026 é segunda", P.weekday("2026-09-07") === 0);
ok("7/9 não é útil", !cal.ehDiaUtil("2026-09-07"));
ok(
  "motivo independência",
  (cal.motivoNaoUtil("2026-09-07") || "").indexOf("Independência") !== -1
);
ok("carnaval não útil", !cal.ehDiaUtil("2026-02-16") && !cal.ehDiaUtil("2026-02-17"));
ok("sexta santa não útil", !cal.ehDiaUtil("2026-04-03"));
ok("recesso 20/12", cal.emRecesso("2025-12-20"));
ok("recesso 25/12", cal.emRecesso("2025-12-25"));
ok("recesso 01/01", cal.emRecesso("2026-01-01"));
ok("recesso 20/01", cal.emRecesso("2026-01-20"));
ok("não recesso 19/12", !cal.emRecesso("2025-12-19"));
ok("não recesso 21/01", !cal.emRecesso("2026-01-21"));
ok("20/12 não é útil", !cal.ehDiaUtil("2025-12-20"));
ok("20/01/2026 é terça", P.weekday("2026-01-20") === 1);
ok("20/01 não é útil", !cal.ehDiaUtil("2026-01-20"));
ok(
  "motivo recesso 20/01",
  (cal.motivoNaoUtil("2026-01-20") || "").indexOf("recesso") !== -1
);
ok("21/01/2026 é quarta", P.weekday("2026-01-21") === 2);
ok("21/01 é útil", cal.ehDiaUtil("2026-01-21"));
eq("próximo dia útil sex→seg", cal.proximoDiaUtil("2026-03-13"), "2026-03-16");
eq("próximo dia útil pula Tiradentes", cal.proximoDiaUtil("2026-04-20"), "2026-04-22");
ok("19/12/2025 é sexta", P.weekday("2025-12-19") === 4);
eq("próximo dia útil atravessa recesso", cal.proximoDiaUtil("2025-12-19"), "2026-01-21");

ok("24/06/2026 é quarta", P.weekday("2026-06-24") === 2);
ok("24/06 livre é útil", new P.CalendarioForense().ehDiaUtil("2026-06-24"));
const ba = new P.CalendarioForense(["2026-06-24"]);
ok("24/06 local não é útil", !ba.ehDiaUtil("2026-06-24"));
eq("próximo após 23/06 com São João", ba.proximoDiaUtil("2026-06-23"), "2026-06-25");

eq("adicionar 5 dias a 16/03", cal.adicionarDiasUteis("2026-03-16", 5), "2026-03-20");
eq("adicionar 5 dias a 18/03", cal.adicionarDiasUteis("2026-03-18", 5), "2026-03-24");
throwsMatch("adicionar rejeita 0", function () {
  cal.adicionarDiasUteis("2026-03-16", 0);
}, ">=");
throwsMatch("adicionar rejeita -1", function () {
  cal.adicionarDiasUteis("2026-03-16", -1);
}, ">=");
eq("listar dias úteis", cal.listarDiasUteis("2026-03-18", 5), [
  "2026-03-18",
  "2026-03-19",
  "2026-03-20",
  "2026-03-23",
  "2026-03-24",
]);

/* ---------- Prazos ---------- */

eq("publicação após sexta", P.dataPublicacao("2026-03-13"), "2026-03-16");
eq("publicação após quarta", P.dataPublicacao("2026-03-11"), "2026-03-12");
eq("publicação pula Tiradentes", P.dataPublicacao("2026-04-20"), "2026-04-22");
eq("início após 16/03", P.inicioDaContagem("2026-03-16"), "2026-03-17");

const r5 = P.calcularPrazo(5, { disponibilizacao: "2026-03-13" });
eq("fluxo 5d disponibilizacao", r5.disponibilizacao, "2026-03-13");
eq("fluxo 5d publicacao", r5.publicacao, "2026-03-16");
eq("fluxo 5d inicio", r5.inicio, "2026-03-17");
eq("fluxo 5d vencimento", r5.vencimento, "2026-03-23");
eq("fluxo 5d dias", r5.dias, 5);
eq("fluxo 5d dobro", r5.dobro, false);
eq("fluxo 5d contados", r5.diasContados, [
  "2026-03-17",
  "2026-03-18",
  "2026-03-19",
  "2026-03-20",
  "2026-03-23",
]);

const rPub = P.calcularPrazo(5, { publicacao: "2026-03-16" });
eq("a partir da publicação: disponib", rPub.disponibilizacao, null);
eq("a partir da publicação: pub", rPub.publicacao, "2026-03-16");
eq("a partir da publicação: inicio", rPub.inicio, "2026-03-17");
eq("a partir da publicação: vence", rPub.vencimento, "2026-03-23");

const rPrev = P.calcularPrazo(5, {
  disponibilizacao: "2026-03-13",
  publicacao: "2026-01-01",
});
eq("disponibilização prevalece", rPrev.publicacao, "2026-03-16");

const r15 = P.calcularPrazo(15, { disponibilizacao: "2026-03-13" });
eq("15d inicio", r15.inicio, "2026-03-17");
eq("15d vencimento", r15.vencimento, "2026-04-07");
ok("15d pula sexta santa", r15.diasContados.indexOf("2026-04-03") === -1);
eq("15d comprimento", r15.diasContados.length, 15);

const rTir = P.calcularPrazo(5, { disponibilizacao: "2026-04-15" });
eq("tiradentes pub", rTir.publicacao, "2026-04-16");
eq("tiradentes inicio", rTir.inicio, "2026-04-17");
ok("tiradentes pulado", rTir.diasContados.indexOf("2026-04-21") === -1);
eq("tiradentes vence", rTir.vencimento, "2026-04-24");

const simples = P.calcularPrazo(15, { disponibilizacao: "2026-03-13" });
const dobro = P.calcularPrazo(15, { disponibilizacao: "2026-03-13", dobro: true });
eq("dobro flag", dobro.dobro, true);
eq("dobro dias", dobro.dias, 30);
eq("dobro mesmo início", dobro.inicio, simples.inicio);
ok("dobro vence depois", dobro.vencimento > simples.vencimento);
eq("dobro comprimento", dobro.diasContados.length, 30);

const livre = P.calcularPrazo(3, { disponibilizacao: "2026-06-22" });
eq("sem local inicio", livre.inicio, "2026-06-24");
eq("sem local vence", livre.vencimento, "2026-06-26");
const comLocal = P.calcularPrazo(3, {
  disponibilizacao: "2026-06-22",
  feriadosLocais: ["2026-06-24"],
});
eq("com local pub", comLocal.publicacao, "2026-06-23");
eq("com local inicio", comLocal.inicio, "2026-06-25");
eq("com local vence", comLocal.vencimento, "2026-06-29");

const receso = P.calcularPrazo(15, { disponibilizacao: "2025-12-10" });
eq("recesso pub", receso.publicacao, "2025-12-11");
eq("recesso inicio", receso.inicio, "2025-12-12");
eq(
  "recesso antes",
  receso.diasContados.filter(function (d) {
    return d <= "2025-12-19";
  }),
  [
    "2025-12-12",
    "2025-12-15",
    "2025-12-16",
    "2025-12-17",
    "2025-12-18",
    "2025-12-19",
  ]
);
ok("não conta 20/12", receso.diasContados.indexOf("2025-12-20") === -1);
ok("não conta 20/01", receso.diasContados.indexOf("2026-01-20") === -1);
eq(
  "recesso depois[0]",
  receso.diasContados.filter(function (d) {
    return d >= "2026-01-21";
  })[0],
  "2026-01-21"
);
eq("recesso vence", receso.vencimento, "2026-02-02");
eq("recesso comprimento", receso.diasContados.length, 15);

const adiaInicio = P.calcularPrazo(5, { disponibilizacao: "2025-12-18" });
eq("início adiado pub", adiaInicio.publicacao, "2025-12-19");
eq("início adiado inicio", adiaInicio.inicio, "2026-01-21");
eq("início adiado vence", adiaInicio.vencimento, "2026-01-27");
ok(
  "todos após recesso",
  adiaInicio.diasContados.every(function (d) {
    return d >= "2026-01-21";
  })
);

const adiaPub = P.calcularPrazo(5, { disponibilizacao: "2025-12-19" });
eq("pub adiada pub", adiaPub.publicacao, "2026-01-21");
eq("pub adiada inicio", adiaPub.inicio, "2026-01-22");
eq("pub adiada vence", adiaPub.vencimento, "2026-01-28");

const noRecesso = P.calcularPrazo(5, { disponibilizacao: "2026-01-05" });
eq("durante recesso pub", noRecesso.publicacao, "2026-01-21");
eq("durante recesso inicio", noRecesso.inicio, "2026-01-22");
eq("durante recesso vence", noRecesso.vencimento, "2026-01-28");

const virada = P.calcularPrazo(2, { publicacao: "2025-12-19" });
eq("virada inicio", virada.inicio, "2026-01-21");
eq("virada vence", virada.vencimento, "2026-01-22");

throwsMatch("exige marco", function () {
  P.calcularPrazo(5, {});
}, "disponibilização");
throwsMatch("rejeita 0", function () {
  P.calcularPrazo(0, { disponibilizacao: "2026-03-13" });
}, "pelo menos 1");
throwsMatch("rejeita negativo", function () {
  P.calcularPrazo(-15, { disponibilizacao: "2026-03-13" });
}, "pelo menos 1");

const texto = P.descrever(P.calcularPrazo(5, { disponibilizacao: "2026-03-13" }));
ok("descrever 13", texto.indexOf("2026-03-13") !== -1);
ok("descrever 16", texto.indexOf("2026-03-16") !== -1);
ok("descrever 17", texto.indexOf("2026-03-17") !== -1);
ok("descrever 23", texto.indexOf("2026-03-23") !== -1);
ok("descrever 5 dias", texto.indexOf("5 dias úteis") !== -1);

const textoDobro = P.descrever(
  P.calcularPrazo(15, { disponibilizacao: "2026-03-13", dobro: true })
);
ok("descrever em dobro", textoDobro.indexOf("em dobro") !== -1);
ok("descrever 30", textoDobro.indexOf("30 dia") !== -1);

/* Cronologia: dias contados batem; pulados têm motivo. */
function conferirCronologia(nome, resultado) {
  const contados = resultado.cronologia
    .filter(function (i) {
      return i.status === "contado";
    })
    .map(function (i) {
      return i.data;
    });
  eq(nome + " cronologia=contados", contados, resultado.diasContados);
  const pulados = resultado.cronologia.filter(function (i) {
    return i.status === "pulado";
  });
  ok(
    nome + " pulados têm motivo",
    pulados.every(function (i) {
      return !!i.motivo;
    })
  );
  const marcos = resultado.cronologia.filter(function (i) {
    return i.status === "marco";
  });
  ok(nome + " tem marco de publicação", marcos.some(function (i) {
    return i.data === resultado.publicacao;
  }));
}

conferirCronologia("5d", r5);
conferirCronologia("15d", r15);
conferirCronologia("recesso", receso);
conferirCronologia("local", comLocal);


/* ---------- Feriados locais embutidos ---------- */

const ba2026 = P.feriadosLocaisEmbutidos(2026, "BA");
eq("BA 2 jul 2026", ba2026["2026-07-02"], "Independência da Bahia (Data Magna)");

const df2026 = P.feriadosLocaisEmbutidos(2026, "DF");
ok("DF não duplica 21 de abril", !Object.prototype.hasOwnProperty.call(df2026, "2026-04-21"));
eq("DF 30 nov 2026", df2026["2026-11-30"], "Dia do Evangélico");
eq(
  "DF anota Fundação de Brasília",
  P.nomeFeriadoNacionalAnotado("2026-04-21", "DF"),
  "Tiradentes / Fundação de Brasília"
);
eq("BA não anota Fundação", P.nomeFeriadoNacionalAnotado("2026-04-21", "BA"), "Tiradentes");

const feira = P.feriadosLocaisEmbutidos(2026, null, "feira-de-santana");
eq("Feira São João", feira["2026-06-24"], "São João");
eq("Feira Santana", feira["2026-07-26"], "Senhora Santana (padroeira)");
ok("Feira inclui 2 de julho estadual", Object.prototype.hasOwnProperty.call(feira, "2026-07-02"));
ok("Feira não inclui 18 de setembro", !Object.prototype.hasOwnProperty.call(feira, "2026-09-18"));

const salvador = P.feriadosLocaisEmbutidos(2026, "BA", "salvador");
eq("Salvador Conceição", salvador["2026-12-08"], "Nossa Senhora da Conceição");
ok("Salvador não inclui 2 de fevereiro", !Object.prototype.hasOwnProperty.call(salvador, "2026-02-02"));

const calBa = new P.CalendarioForense(null, "BA");
ok("2 jul 2026 não é útil na BA", !calBa.ehDiaUtil("2026-07-02"));
ok("2 jul 2026 é útil sem UF", new P.CalendarioForense().ehDiaUtil("2026-07-02"));

const semLocal = P.calcularPrazo(3, { disponibilizacao: "2026-06-19" });
const comFeira = P.calcularPrazo(3, {
  disponibilizacao: "2026-06-19",
  municipio: "feira-de-santana",
});
eq("vencimento sem Feira", semLocal.vencimento, "2026-06-25");
eq("vencimento com Feira (pula São João)", comFeira.vencimento, "2026-06-26");
ok("São João não entra na contagem", comFeira.diasContados.indexOf("2026-06-24") === -1);

throwsMatch("UF inválida", function () {
  P.normalizarUf("XX");
}, "UF desconhecida");

eq("slug Brasília", P.normalizarMunicipio("Brasília"), "brasilia");

/* ---------- Cruzamento com Python ---------- */

const casos = [
  { dias: 5, disponibilizacao: "2026-03-13" },
  { dias: 5, publicacao: "2026-03-16" },
  { dias: 15, disponibilizacao: "2026-03-13" },
  { dias: 5, disponibilizacao: "2026-04-15" },
  { dias: 15, disponibilizacao: "2026-03-13", dobro: true },
  { dias: 3, disponibilizacao: "2026-06-22" },
  { dias: 3, disponibilizacao: "2026-06-22", feriados_locais: ["2026-06-24"] },
  { dias: 15, disponibilizacao: "2025-12-10" },
  { dias: 5, disponibilizacao: "2025-12-18" },
  { dias: 5, disponibilizacao: "2025-12-19" },
  { dias: 5, disponibilizacao: "2026-01-05" },
  { dias: 2, publicacao: "2025-12-19" },
  { dias: 15, disponibilizacao: "2026-04-20" },
  { dias: 10, disponibilizacao: "2026-11-17" },
  { dias: 10, disponibilizacao: "2023-11-17" },
  { dias: 5, disponibilizacao: "2024-02-09" },
  { dias: 8, disponibilizacao: "2026-09-02" },
  { dias: 1, disponibilizacao: "2026-03-13" },
  { dias: 30, publicacao: "2026-03-16", dobro: true },
  { dias: 15, disponibilizacao: "2025-12-10", feriados_locais: ["2026-01-21"] },
  { dias: 3, disponibilizacao: "2026-06-19", uf: "BA", municipio: "feira-de-santana" },
  { dias: 5, disponibilizacao: "2026-06-26", uf: "BA" },
  { dias: 5, disponibilizacao: "2026-11-23", uf: "DF" },
];

const py = `
import json, sys
from datetime import date
sys.path.insert(0, ${JSON.stringify(path.join(ROOT, "src"))})
from prazos_cpc import calcular_prazo, pascoa, feriados_nacionais

casos = json.loads(sys.stdin.read())
saida = []
for caso in casos:
    kwargs = {}
    if caso.get("disponibilizacao"):
        y, m, d = map(int, caso["disponibilizacao"].split("-"))
        kwargs["disponibilizacao"] = date(y, m, d)
    if caso.get("publicacao"):
        y, m, d = map(int, caso["publicacao"].split("-"))
        kwargs["publicacao"] = date(y, m, d)
    if caso.get("dobro"):
        kwargs["dobro"] = True
    if caso.get("feriados_locais"):
        kwargs["feriados_locais"] = [
            date(*map(int, x.split("-"))) for x in caso["feriados_locais"]
        ]
    if caso.get("uf"):
        kwargs["uf"] = caso["uf"]
    if caso.get("municipio"):
        kwargs["municipio"] = caso["municipio"]
    r = calcular_prazo(caso["dias"], **kwargs)
    saida.append({
        "disponibilizacao": r.disponibilizacao.isoformat() if r.disponibilizacao else None,
        "publicacao": r.publicacao.isoformat(),
        "inicio": r.inicio.isoformat(),
        "vencimento": r.vencimento.isoformat(),
        "dias": r.dias,
        "dobro": r.dobro,
        "dias_contados": [d.isoformat() for d in r.dias_contados],
    })

pascoas = {str(ano): pascoa(ano).isoformat() for ano in range(2020, 2029)}
feriados = {
    str(ano): {d.isoformat(): n for d, n in feriados_nacionais(ano).items()}
    for ano in (2023, 2024, 2026)
}
json.dump({"casos": saida, "pascoas": pascoas, "feriados": feriados}, sys.stdout, ensure_ascii=False)
`;

let python;
try {
  python = JSON.parse(
    execFileSync("python3", ["-c", py], {
      input: JSON.stringify(casos),
      cwd: ROOT,
      encoding: "utf8",
    })
  );
} catch (err) {
  failed += 1;
  console.error("FAIL não foi possível executar o cruzamento com Python");
  console.error(String(err.stderr || err.message || err));
  python = null;
}

if (python) {
  Object.keys(PASCOAS).forEach(function (ano) {
    eq("cruzamento páscoa " + ano, python.pascoas[ano], PASCOAS[ano]);
    eq("JS páscoa = Python " + ano, P.pascoa(+ano), python.pascoas[ano]);
  });

  [2023, 2024, 2026].forEach(function (ano) {
    const js = P.feriadosNacionais(ano);
    const pyF = python.feriados[String(ano)];
    eq("cruzamento feriados " + ano, js, pyF);
  });

  casos.forEach(function (caso, i) {
    const esperado = python.casos[i];
    const opcoes = {
      disponibilizacao: caso.disponibilizacao || null,
      publicacao: caso.publicacao || null,
      dobro: !!caso.dobro,
      feriadosLocais: caso.feriados_locais || [],
      uf: caso.uf || null,
      municipio: caso.municipio || null,
    };
    const r = P.calcularPrazo(caso.dias, opcoes);
    const nome = "cruzamento #" + (i + 1) + " " + ident(caso);
    eq(nome + " pub", r.publicacao, esperado.publicacao);
    eq(nome + " inicio", r.inicio, esperado.inicio);
    eq(nome + " vence", r.vencimento, esperado.vencimento);
    eq(nome + " dias", r.dias, esperado.dias);
    eq(nome + " dobro", r.dobro, esperado.dobro);
    eq(nome + " contados", r.diasContados, esperado.dias_contados);
    eq(nome + " disponib", r.disponibilizacao, esperado.disponibilizacao);
  });
}

console.log(
  "test_web.js: " + passed + " ok, " + failed + " falha(s)."
);
process.exit(failed === 0 ? 0 : 1);
