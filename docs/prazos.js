/* prazos-cpc — regras de contagem de prazos processuais cíveis (CPC/2015).
 *
 * Porta fiel da biblioteca Python em src/prazos_cpc/. Sem dependências
 * externas. Funciona no navegador e no Node.
 *
 * Art. 219: computam-se somente os dias úteis.
 * Art. 220: suspensão de 20/12 a 20/01, inclusive (recesso forense).
 * Art. 224, caput: exclui o dia do começo e inclui o do vencimento.
 * Art. 224, § 2º: publicação = primeiro dia útil seguinte à disponibilização no DJEN.
 * Art. 224, § 3º: a contagem inicia no primeiro dia útil seguinte ao da publicação.
 * Arts. 180, 183, 186 e 229: a flag "dobro" apenas dobra os dias informados.
 */
(function (root) {
  "use strict";

  var FERIADOS_FIXOS = [
    [1, 1, "Confraternização Universal", 0],
    [4, 21, "Tiradentes", 0],
    [5, 1, "Dia do Trabalho", 0],
    [9, 7, "Independência do Brasil", 0],
    [10, 12, "Nossa Senhora Aparecida", 0],
    [11, 2, "Finados", 0],
    [11, 15, "Proclamação da República", 0],
    [11, 20, "Dia Nacional de Zumbi e da Consciência Negra", 2024],
    [12, 25, "Natal", 0],
  ];


  /* Feriados estaduais e municipais optativos (mesma tabela de src/prazos_cpc/locais.py). */
  var NOMES_UF = {
    AL: "Alagoas",
    AM: "Amazonas",
    BA: "Bahia",
    CE: "Ceará",
    DF: "Distrito Federal",
    MA: "Maranhão",
    PA: "Pará",
    PB: "Paraíba",
    PE: "Pernambuco",
    RJ: "Rio de Janeiro",
    RS: "Rio Grande do Sul",
    SE: "Sergipe",
    SP: "São Paulo",
  };

  var MUNICIPIOS = {
    "feira-de-santana": { uf: "BA", nome: "Feira de Santana" },
    salvador: { uf: "BA", nome: "Salvador" },
    brasilia: { uf: "DF", nome: "Brasília" },
  };

  /* [mês, dia, nome, jaNacional] */
  var FERIADOS_ESTADUAIS = {
    AL: [[9, 16, "Emancipação política de Alagoas", false]],
    AM: [[9, 5, "Elevação do Amazonas à categoria de província", false]],
    BA: [[7, 2, "Independência da Bahia (Data Magna)", false]],
    CE: [[3, 25, "Data Magna do Ceará", false]],
    DF: [
      [4, 21, "Fundação de Brasília", true],
      [11, 30, "Dia do Evangélico", false],
    ],
    MA: [[7, 28, "Adesão do Maranhão à Independência", false]],
    PA: [[8, 15, "Adesão do Pará à Independência", false]],
    PB: [[8, 5, "Emancipação política da Paraíba", false]],
    PE: [[3, 6, "Data Magna de Pernambuco (Revolução Pernambucana)", false]],
    RJ: [[4, 23, "São Jorge", false]],
    RS: [[9, 20, "Revolução Farroupilha", false]],
    SE: [[7, 8, "Emancipação política de Sergipe", false]],
    SP: [[7, 9, "Revolução Constitucionalista de 1932", false]],
  };

  var FERIADOS_MUNICIPAIS = {
    "BA|feira-de-santana": [
      [6, 24, "São João", false],
      [7, 26, "Senhora Santana (padroeira)", false],
    ],
    "BA|salvador": [
      [6, 24, "São João", false],
      [12, 8, "Nossa Senhora da Conceição", false],
    ],
    "DF|brasilia": [],
  };

  var SEMANA = [
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
  ];

  var MESES = [
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
  ];

  function pad2(n) {
    return n < 10 ? "0" + n : String(n);
  }

  function fromISO(s) {
    if (typeof s !== "string") {
      throw new Error("Data inválida: " + s);
    }
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s.trim());
    if (!m) {
      throw new Error("Data inválida: " + s);
    }
    var y = +m[1];
    var mo = +m[2];
    var d = +m[3];
    var dt = new Date(Date.UTC(y, mo - 1, d));
    if (
      dt.getUTCFullYear() !== y ||
      dt.getUTCMonth() !== mo - 1 ||
      dt.getUTCDate() !== d
    ) {
      throw new Error("Data inválida: " + s);
    }
    return dt;
  }

  function toISO(dt) {
    return (
      dt.getUTCFullYear() +
      "-" +
      pad2(dt.getUTCMonth() + 1) +
      "-" +
      pad2(dt.getUTCDate())
    );
  }

  function addDays(iso, n) {
    var dt = fromISO(iso);
    dt.setUTCDate(dt.getUTCDate() + n);
    return toISO(dt);
  }

  /* Segunda = 0 … domingo = 6 (igual a datetime.date.weekday no Python). */
  function weekday(iso) {
    return (fromISO(iso).getUTCDay() + 6) % 7;
  }

  function parts(iso) {
    var dt = fromISO(iso);
    return {
      year: dt.getUTCFullYear(),
      month: dt.getUTCMonth() + 1,
      day: dt.getUTCDate(),
    };
  }

  function cmpISO(a, b) {
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
  }

  function formatarData(iso) {
    var p = parts(iso);
    return (
      SEMANA[weekday(iso)] +
      ", " +
      p.day +
      " de " +
      MESES[p.month - 1] +
      " de " +
      p.year
    );
  }

  function formatarDataCurta(iso) {
    var p = parts(iso);
    return pad2(p.day) + "/" + pad2(p.month) + "/" + p.year;
  }

  /* Algoritmo gregoriano de Meeus/Jones/Butcher (ano >= 1583). */
  function pascoa(ano) {
    if (ano < 1583) {
      throw new Error(
        "O algoritmo gregoriano da Páscoa exige ano >= 1583, recebido " + ano + "."
      );
    }
    var a = ano % 19;
    var b = Math.floor(ano / 100);
    var c = ano % 100;
    var d = Math.floor(b / 4);
    var e = b % 4;
    var f = Math.floor((b + 8) / 25);
    var g = Math.floor((b - f + 1) / 3);
    var h = (19 * a + b - d - g + 15) % 30;
    var i = Math.floor(c / 4);
    var k = c % 4;
    var l_ = (32 + 2 * e + 2 * i - h - k) % 7;
    var m = Math.floor((a + 11 * h + 22 * l_) / 451);
    var mes = Math.floor((h + l_ - 7 * m + 114) / 31);
    var dia = ((h + l_ - 7 * m + 114) % 31) + 1;
    return toISO(new Date(Date.UTC(ano, mes - 1, dia)));
  }

  function feriadosMoveis(ano) {
    var easter = pascoa(ano);
    var mapa = {};
    mapa[addDays(easter, -48)] = "Segunda-feira de Carnaval";
    mapa[addDays(easter, -47)] = "Terça-feira de Carnaval";
    mapa[addDays(easter, -2)] = "Sexta-feira Santa";
    mapa[addDays(easter, 60)] = "Corpus Christi";
    return mapa;
  }

  function feriadosNacionais(ano) {
    if (ano < 1) {
      throw new Error("Ano inválido: " + ano + ".");
    }
    var resultado = {};
    for (var i = 0; i < FERIADOS_FIXOS.length; i++) {
      var item = FERIADOS_FIXOS[i];
      var mes = item[0];
      var dia = item[1];
      var nome = item[2];
      var desde = item[3];
      if (ano >= desde) {
        resultado[toISO(new Date(Date.UTC(ano, mes - 1, dia)))] = nome;
      }
    }
    var moveis = feriadosMoveis(ano);
    var chaves = Object.keys(moveis);
    for (var j = 0; j < chaves.length; j++) {
      resultado[chaves[j]] = moveis[chaves[j]];
    }
    var ordenado = {};
    Object.keys(resultado)
      .sort()
      .forEach(function (k) {
        ordenado[k] = resultado[k];
      });
    return ordenado;
  }

  function nomeFeriadoNacional(iso) {
    var p = parts(iso);
    var mapa = feriadosNacionais(p.year);
    return mapa[iso] || null;
  }


  function stripAcentosSimples(s) {
    return String(s)
      .toLowerCase()
      .replace(/[áàâã]/g, "a")
      .replace(/[éê]/g, "e")
      .replace(/í/g, "i")
      .replace(/[óôõ]/g, "o")
      .replace(/[úü]/g, "u")
      .replace(/ç/g, "c");
  }

  function normalizarUf(uf) {
    if (uf == null || String(uf).trim() === "") {
      return null;
    }
    var sigla = String(uf).trim().toUpperCase();
    if (!Object.prototype.hasOwnProperty.call(NOMES_UF, sigla)) {
      throw new Error(
        "UF desconhecida: " + uf + ". Use uma destas: " + Object.keys(NOMES_UF).sort().join(", ") + "."
      );
    }
    return sigla;
  }

  function normalizarMunicipio(municipio) {
    if (municipio == null || String(municipio).trim() === "") {
      return null;
    }
    var slug = stripAcentosSimples(municipio)
      .replace(/_/g, "-")
      .replace(/\s+/g, "-")
      .replace(/-+/g, "-")
      .replace(/^-|-$/g, "");
    if (!Object.prototype.hasOwnProperty.call(MUNICIPIOS, slug)) {
      throw new Error(
        "Município desconhecido: " +
          municipio +
          ". Há tabela embutida para: " +
          Object.keys(MUNICIPIOS).sort().join(", ") +
          "."
      );
    }
    return slug;
  }

  function resolverLocalidade(uf, municipio) {
    var slug = normalizarMunicipio(municipio);
    var sigla = normalizarUf(uf);
    if (slug && !sigla) {
      sigla = MUNICIPIOS[slug].uf;
    }
    if (slug && sigla && MUNICIPIOS[slug].uf !== sigla) {
      throw new Error(
        "O município " + MUNICIPIOS[slug].nome + " pertence à UF " + MUNICIPIOS[slug].uf + ", não a " + sigla + "."
      );
    }
    return { uf: sigla, municipio: slug };
  }

  function feriadosLocaisEmbutidos(ano, uf, municipio, incluirJaNacionais) {
    if (ano < 1) {
      throw new Error("Ano inválido: " + ano + ".");
    }
    var loc = resolverLocalidade(uf, municipio);
    var itens = [];
    if (loc.uf && FERIADOS_ESTADUAIS[loc.uf]) {
      itens = itens.concat(FERIADOS_ESTADUAIS[loc.uf]);
    }
    if (loc.uf && loc.municipio) {
      var chave = loc.uf + "|" + loc.municipio;
      if (FERIADOS_MUNICIPAIS[chave]) {
        itens = itens.concat(FERIADOS_MUNICIPAIS[chave]);
      }
    }
    var resultado = {};
    for (var i = 0; i < itens.length; i++) {
      var item = itens[i];
      if (item[3] && !incluirJaNacionais) {
        continue;
      }
      var iso = toISO(new Date(Date.UTC(ano, item[0] - 1, item[1])));
      resultado[iso] = item[2];
    }
    var ordenado = {};
    Object.keys(resultado)
      .sort()
      .forEach(function (k) {
        ordenado[k] = resultado[k];
      });
    return ordenado;
  }

  function nomeFeriadoLocal(iso, uf, municipio) {
    var p = parts(iso);
    var mapa = feriadosLocaisEmbutidos(p.year, uf, municipio, false);
    return mapa[iso] || null;
  }

  function nomeFeriadoNacionalAnotado(iso, uf, municipio) {
    var base = nomeFeriadoNacional(iso);
    if (!base) {
      return null;
    }
    var loc = resolverLocalidade(uf, municipio);
    var p = parts(iso);
    if (loc.uf === "DF" && p.month === 4 && p.day === 21) {
      return "Tiradentes / Fundação de Brasília";
    }
    return base;
  }

  function municipiosDaUf(uf) {
    var sigla = normalizarUf(uf);
    var lista = [];
    Object.keys(MUNICIPIOS).forEach(function (slug) {
      if (!sigla || MUNICIPIOS[slug].uf === sigla) {
        lista.push({ slug: slug, nome: MUNICIPIOS[slug].nome, uf: MUNICIPIOS[slug].uf });
      }
    });
    lista.sort(function (a, b) {
      return a.nome < b.nome ? -1 : a.nome > b.nome ? 1 : 0;
    });
    return lista;
  }

  /* Porta de carregar_feriados_locais para texto (não lê arquivo). */
  function analisarFeriadosLocais(origem) {
    if (origem == null || origem === "") {
      return [];
    }
    if (Array.isArray(origem)) {
      var out = [];
      for (var i = 0; i < origem.length; i++) {
        out.push(toISO(fromISO(String(origem[i]))));
      }
      return uniqSorted(out);
    }
    var linhas = String(origem).split(/\r?\n/);
    var datas = [];
    for (var n = 0; n < linhas.length; n++) {
      var bruta = linhas[n].trim();
      if (!bruta || bruta.charAt(0) === "#") {
        continue;
      }
      var token = bruta.replace(/#/g, " ").trim().split(/\s+/)[0];
      var iso = normalizarDataToken(token);
      if (!iso) {
        throw new Error(
          "Data inválida na linha " + (n + 1) + ": " + JSON.stringify(token) + "."
        );
      }
      datas.push(iso);
    }
    return uniqSorted(datas);
  }

  /* Aceita AAAA-MM-DD (como a biblioteca Python) e também DD/MM/AAAA na UI. */
  function normalizarDataToken(token) {
    if (!token) return null;
    token = token.trim();
    try {
      return toISO(fromISO(token));
    } catch (e) {
      /* continua */
    }
    var br = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(token);
    if (br) {
      try {
        return toISO(
          fromISO(br[3] + "-" + pad2(+br[2]) + "-" + pad2(+br[1]))
        );
      } catch (e2) {
        return null;
      }
    }
    return null;
  }

  function uniqSorted(arr) {
    var seen = {};
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      if (!seen[arr[i]]) {
        seen[arr[i]] = true;
        out.push(arr[i]);
      }
    }
    out.sort();
    return out;
  }

  function conjunto(arr) {
    var s = {};
    for (var i = 0; i < arr.length; i++) {
      s[arr[i]] = true;
    }
    return s;
  }

  function CalendarioForense(feriadosLocais, uf, municipio) {
    var loc = resolverLocalidade(uf, municipio);
    this._uf = loc.uf;
    this._municipio = loc.municipio;
    this._feriadosLocais = conjunto(
      feriadosLocais == null ? [] : analisarFeriadosLocais(feriadosLocais)
    );
    this._cacheNacionais = {};
    this._cacheEmbutidos = {};
  }

  CalendarioForense.prototype.feriadosLocaisLista = function () {
    return Object.keys(this._feriadosLocais).sort();
  };

  CalendarioForense.prototype.feriadosNacionaisDoAno = function (ano) {
    if (!this._cacheNacionais[ano]) {
      this._cacheNacionais[ano] = feriadosNacionais(ano);
    }
    return this._cacheNacionais[ano];
  };

  CalendarioForense.prototype.emRecesso = function (iso) {
    var p = parts(iso);
    return (p.month === 12 && p.day >= 20) || (p.month === 1 && p.day <= 20);
  };

  CalendarioForense.prototype.ehFimDeSemana = function (iso) {
    return weekday(iso) >= 5;
  };

  CalendarioForense.prototype.ehFeriadoNacional = function (iso) {
    var p = parts(iso);
    return Object.prototype.hasOwnProperty.call(
      this.feriadosNacionaisDoAno(p.year),
      iso
    );
  };

  CalendarioForense.prototype.feriadosEmbutidosDoAno = function (ano) {
    if (!this._cacheEmbutidos[ano]) {
      this._cacheEmbutidos[ano] = feriadosLocaisEmbutidos(
        ano,
        this._uf,
        this._municipio,
        false
      );
    }
    return this._cacheEmbutidos[ano];
  };

  CalendarioForense.prototype.ehFeriadoLocal = function (iso) {
    if (Object.prototype.hasOwnProperty.call(this._feriadosLocais, iso)) {
      return true;
    }
    var p = parts(iso);
    return Object.prototype.hasOwnProperty.call(
      this.feriadosEmbutidosDoAno(p.year),
      iso
    );
  };

  CalendarioForense.prototype.motivoNaoUtil = function (iso) {
    if (this.emRecesso(iso)) {
      return "recesso forense (art. 220 do CPC)";
    }
    if (this.ehFimDeSemana(iso)) {
      return weekday(iso) === 5 ? "sábado" : "domingo";
    }
    if (this.ehFeriadoNacional(iso)) {
      return nomeFeriadoNacionalAnotado(iso, this._uf, this._municipio) || "feriado nacional";
    }
    if (this.ehFeriadoLocal(iso)) {
      return nomeFeriadoLocal(iso, this._uf, this._municipio) || "feriado local";
    }
    return null;
  };

  CalendarioForense.prototype.ehDiaUtil = function (iso) {
    return this.motivoNaoUtil(iso) === null;
  };

  CalendarioForense.prototype.proximoDiaUtil = function (iso) {
    var candidato = addDays(iso, 1);
    while (!this.ehDiaUtil(candidato)) {
      candidato = addDays(candidato, 1);
    }
    return candidato;
  };

  CalendarioForense.prototype.diaUtilAtualOuSeguinte = function (iso) {
    return this.ehDiaUtil(iso) ? iso : this.proximoDiaUtil(iso);
  };

  CalendarioForense.prototype.adicionarDiasUteis = function (inicio, dias) {
    if (dias < 1) {
      throw new Error(
        "A quantidade de dias úteis deve ser >= 1, recebido " + dias + "."
      );
    }
    var atual = this.diaUtilAtualOuSeguinte(inicio);
    var contados = 1;
    while (contados < dias) {
      atual = this.proximoDiaUtil(atual);
      contados += 1;
    }
    return atual;
  };

  CalendarioForense.prototype.listarDiasUteis = function (inicio, dias) {
    if (dias < 1) {
      throw new Error(
        "A quantidade de dias úteis deve ser >= 1, recebido " + dias + "."
      );
    }
    var atual = this.diaUtilAtualOuSeguinte(inicio);
    var resultado = [atual];
    while (resultado.length < dias) {
      atual = this.proximoDiaUtil(atual);
      resultado.push(atual);
    }
    return resultado;
  };

  function dataPublicacao(disponibilizacao, calendario) {
    var cal = calendario || new CalendarioForense();
    return cal.proximoDiaUtil(disponibilizacao);
  }

  function inicioDaContagem(publicacao, calendario) {
    var cal = calendario || new CalendarioForense();
    return cal.proximoDiaUtil(publicacao);
  }

  function montarCronologia(cal, disponibilizacao, publicacao, diasContados) {
    var inicioFaixa = disponibilizacao || publicacao;
    var vencimento = diasContados[diasContados.length - 1];
    var setContados = conjunto(diasContados);
    var lista = [];
    var numero = 0;
    var atual = inicioFaixa;
    while (cmpISO(atual, vencimento) <= 0) {
      var item = {
        data: atual,
        status: "",
        rotulo: "",
        motivo: null,
      };
      if (disponibilizacao && atual === disponibilizacao) {
        item.status = "marco";
        item.rotulo = "Disponibilização no DJEN";
        item.motivo = cal.motivoNaoUtil(atual);
      } else if (atual === publicacao) {
        item.status = "marco";
        item.rotulo = "Publicação (art. 224, § 2º)";
        item.motivo =
          "Excluída da contagem: o prazo inicia no primeiro dia útil seguinte (art. 224, caput e § 3º)";
      } else if (setContados[atual]) {
        numero += 1;
        item.status = "contado";
        item.rotulo = "Dia " + numero + " da contagem";
        item.motivo = null;
      } else {
        item.status = "pulado";
        item.rotulo = "Não computado";
        item.motivo = cal.motivoNaoUtil(atual) || "dia não útil";
      }
      lista.push(item);
      atual = addDays(atual, 1);
    }
    return lista;
  }

  function calcularPrazo(dias, opcoes) {
    opcoes = opcoes || {};
    if (dias < 1) {
      throw new Error(
        "O prazo deve ser de pelo menos 1 dia, recebido " + dias + "."
      );
    }
    var disponibilizacao = opcoes.disponibilizacao || null;
    var publicacao = opcoes.publicacao || null;
    var dobro = !!opcoes.dobro;
    if (!disponibilizacao && !publicacao) {
      throw new Error(
        "Informe a data de disponibilização no DJEN ou a de publicação/intimação."
      );
    }

    var cal =
      opcoes.calendario ||
      new CalendarioForense(
        opcoes.feriadosLocais || null,
        opcoes.uf || null,
        opcoes.municipio || null
      );

    var disponib = disponibilizacao;
    if (disponib) {
      publicacao = dataPublicacao(disponib, cal);
    }

    var diasEfetivos = dobro ? dias * 2 : dias;
    var inicio = inicioDaContagem(publicacao, cal);
    var diasContados = cal.listarDiasUteis(inicio, diasEfetivos);
    var vencimento = diasContados[diasContados.length - 1];

    return {
      disponibilizacao: disponib,
      publicacao: publicacao,
      inicio: inicio,
      vencimento: vencimento,
      dias: diasEfetivos,
      diasInformados: dias,
      dobro: dobro,
      diasContados: diasContados,
      cronologia: montarCronologia(cal, disponib, publicacao, diasContados),
    };
  }

  function descrever(resultado) {
    var linhas = [];
    if (resultado.disponibilizacao) {
      linhas.push(
        "Disponibilização no DJEN: " + resultado.disponibilizacao
      );
    }
    linhas.push("Publicação/intimação:     " + resultado.publicacao);
    linhas.push("Início da contagem:       " + resultado.inicio);
    linhas.push("Vencimento:               " + resultado.vencimento);
    var origem = resultado.dobro
      ? resultado.dias / 2 + " dias úteis, em dobro"
      : resultado.dias + " dias úteis";
    linhas.push(
      "Prazo:                    " +
        origem +
        " (" +
        resultado.dias +
        " dia(s) útil(eis) contado(s))"
    );
    return linhas.join("\n");
  }

  var api = {
    pascoa: pascoa,
    feriadosMoveis: feriadosMoveis,
    feriadosNacionais: feriadosNacionais,
    nomeFeriadoNacional: nomeFeriadoNacional,
    feriadosLocaisEmbutidos: feriadosLocaisEmbutidos,
    nomeFeriadoLocal: nomeFeriadoLocal,
    nomeFeriadoNacionalAnotado: nomeFeriadoNacionalAnotado,
    normalizarUf: normalizarUf,
    normalizarMunicipio: normalizarMunicipio,
    resolverLocalidade: resolverLocalidade,
    municipiosDaUf: municipiosDaUf,
    NOMES_UF: NOMES_UF,
    MUNICIPIOS: MUNICIPIOS,
    analisarFeriadosLocais: analisarFeriadosLocais,
    normalizarDataToken: normalizarDataToken,
    CalendarioForense: CalendarioForense,
    dataPublicacao: dataPublicacao,
    inicioDaContagem: inicioDaContagem,
    calcularPrazo: calcularPrazo,
    descrever: descrever,
    addDays: addDays,
    weekday: weekday,
    formatarData: formatarData,
    formatarDataCurta: formatarDataCurta,
    toISO: toISO,
    fromISO: fromISO,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.PrazosCPC = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
