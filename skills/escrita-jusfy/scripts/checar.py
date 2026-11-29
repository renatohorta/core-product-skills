#!/usr/bin/env python3
"""Aponta sinais de texto de IA (slop) e palavras que a Jusfy não usa.

Uso:
    python3 checar.py arquivo.md            # um ou mais arquivos
    cat texto.txt | python3 checar.py -     # stdin
    python3 checar.py --json arquivo.md     # saída em JSON
    python3 checar.py --estrito arquivo.md  # olha também texto entre aspas e `código` (por padrão é ignorado)
    python3 checar.py --externo email.md    # texto para cliente: aponta jargão interno; aceita saudação
    python3 checar.py --blocos msgs.md      # várias mensagens no arquivo, separadas por --- ou ##
    python3 checar.py --ano=2027 texto.md   # ano das datas dd/mm sem ano (padrão: ano corrente, ou o
                                            # seguinte se a data cair mais de 60 dias antes de hoje)

Trechos entre <!-- checar: off --> e <!-- checar: on --> são ignorados (útil em catálogos de exemplos).
Só biblioteca padrão. Não reescreve nada: lista linha, trecho e a troca sugerida.
Saída 0 = nada encontrado; 1 = há sinais. Um sinal é uma dica, não uma regra: leia o trecho e decida.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
import unicodedata

# (padrão regex, categoria, sugestão). Padrões sem acento também casam com acento (ver normalizar).
TERMOS: list[tuple[str, str, str]] = [
    # palavras-muleta
    (r"\brobust[oa]s?\b", "muleta", "diga o quê e o efeito (ex.: 'cai menos', 'aguenta 3x o volume')"),
    (r"\bgarant(ir|imos|ido|indo|e|em)\b", "muleta", "diga a ação: 'a partir de hoje, X faz Y'"),
    (r"\botimiza(r|cao|coes|do|da)\b", "muleta", "diga o ganho com número ('usa metade da memória')"),
    (r"\balavanc(ar|a|amos)\b", "muleta", "diga o efeito concreto"),
    (r"\bescalave(l|is)\b", "muleta", "corte, ou diga o ganho concreto"),
    (r"\bsustentave(l|is)\b", "muleta", "corte, ou diga o ganho concreto"),
    (r"\bassertiv[oa]s?\b", "muleta", "diga o que acerta e quanto"),
    (r"\bcelere\b", "muleta", "'no mesmo dia', 'em 2 horas'"),
    (r"\binsights?\b", "muleta", "diga o que viu, com número"),
    (r"\becossistema\b", "muleta", "nomeie os produtos ou parceiros"),
    (r"\bfundacao\b|\balicerce\b", "muleta", "'base'"),
    (r"\bsolucoes\b", "muleta", "nomeie o produto (JusScore, Novo GDC, white label…)"),
    (r"\bde forma (eficiente|inteligente|agil|estrategica|robusta)\b", "muleta", "corte o advérbio; mostre o resultado"),
    (r"\bjornada do (usuario|cliente)\b", "muleta", "diga o caminho concreto ('do cadastro ao primeiro processo')"),
    # conectivos e frases vazias
    (r"\bvale (ressaltar|destacar|registrar|lembrar|mencionar)\b", "frase vazia", "corte; vá direto ao fato"),
    (r"\be importante (destacar|ressaltar|mencionar|lembrar|notar)\b", "frase vazia", "corte; se importa, ponha em primeiro"),
    (r"\bsendo assim\b|\bdessa forma\b|\bdesta forma\b", "frase vazia", "corte o conectivo"),
    (r"\bnesse sentido\b|\bneste sentido\b|\bdiante disso\b|\bposto isso\b", "frase vazia", "comece pelo que você entendeu"),
    (r"\bem suma\b|\bem resumo\b|\bpor fim\b", "frase vazia", "o resumo vai no começo, não no fim"),
    (r"^\s*como parte d[aoe]s?\b", "frase vazia", "abra com o fato: 'Ontem trocamos X por Y.'"),
    (r"\bpassando (para|pra) (comunicar|avisar|informar)\b", "frase vazia", "vá direto ao que mudou"),
    (r"\bem virtude d[eoa]s?\b|\bno que tange\b|\bno que diz respeito\b", "frase vazia", "fale simples"),
    (r"\bfico a disposicao\b|\bestou a disposicao\b|\bnao hesite[m]?\b", "frase vazia", "corte"),
    (r"(?:^\s*|(?<=[.!?:]\s))a ideia e\b", "frase vazia", "diga o que vai acontecer: 'Vamos fazer X.'"),
    (r"\bgostaria de (compartilhar|trazer|alinhar)\b", "frase vazia", "diga a coisa"),
    (r"\bcontamos com (a colaboracao|o apoio|o alinhamento)\b", "frase vazia", "o pedido concreto, com prazo"),
    (r"\bespero que (estejam|esteja) (todos )?bem\b", "frase vazia", "corte"),
    (r"\bo ponto (critico|central|chave) e\b", "estrutura", "diga o ponto direto"),
    (r"\b(duvidas?|pergunt\w*)\b[^.?!]{0,30}\baqui na thread\b", "frase vazia",
     "corte; quem tem dúvida responde na thread de qualquer jeito"),
    (r"\bpor que isso importa\??", "estrutura", "a resposta vira a primeira frase do texto"),
    (r"\bmas afinal\b|\bo que muda na pratica\??", "estrutura", "diga o que muda na primeira linha"),
    (r"\bnao (e|foi|era) (so|apenas|simplesmente)\b.{0,80}?\b(mas|e sim|:)", "estrutura", "diga a coisa direto, sem o contraste"),
    (r"\bnao apenas\b.{0,80}?\bmas tambem\b", "estrutura", "diga a coisa direto, sem o contraste"),
    (r"\btalvez seja interessante\b|\bseria interessante considerar\b", "tom", "proponha: 'Proposta: …'"),
    (r"\bdesculp(e|em) (o )?incomod", "tom", "vá direto à pergunta"),
    # calques
    (r"\benderec(ar|ou|ado|ada|ando|amos)\b", "calque", "'tratar', 'passar para', 'resolver'"),
    (r"\bperform(ar|ou|ando|ance)\b", "calque", "diga o número: 'converteu 1,2%'"),
    (r"\bimpact(ar|ou|ando) positivamente\b", "calque", "diga o efeito e quanto"),
    (r"\bmitig(ar|ando|ou|acao)\b", "calque", "diga o que evita: 'para o cliente não ficar sem crédito'"),
    (r"\ba nivel de\b", "calque", "'na', 'no', 'em'"),
    (r"\bownership\b|\bstakeholders?\b|\bdeliverables?\b", "calque", "'responsável', 'quem decide', 'entrega'"),
    # frases dos modelos copiadas
    (r"\bde forma (muito )?simples,? o trade-?off\b", "modelo copiado", "frase do modelo; escreva o trade-off com as suas palavras"),
    (r"(^|[.!]\s*)bora[.!]?\s*$", "modelo copiado", "'Bora' no fim soa forçado; diga o próximo passo"),
    (r"\benquanto isso, o suporte\b", "modelo copiado", "frase do exemplo; diga a paliativa real e se ela resolve"),
    (r"\bexemplo para reproduzir\b", "modelo copiado", "'Exemplo: conta X, dd/mm hh:mm'"),
    # fechos e pedidos vagos
    (r"\bqualquer (duvida|ponto|coisa)\b", "frase vazia", "corte; só diga onde tirar dúvida se não for a própria thread (formulário, pessoa)"),
    (r"\bajuda para\b|\bum help\b", "pedido", "'ajuda' não é pedido: diga a ação e o prazo"),
    (r"\bnao (e|sera) mais feit[oa]\b|\bpassara a ser\b|\bsolicita-se\b", "tom", "voz ativa: 'não façam mais X'"),
    # ambiguidade conhecida
    (r"\bestorno\b.{0,60}\breembolso\b|\breembolso\b.{0,60}\bestorno\b", "armadilha", "escolha um: reembolso ou estorno"),
    (r"\bone\b,? ultimate\b", "vocabulário", "'Core, Ultimate, Black' (One é o nome antigo do Core)"),
    # engenharia: palavras que o time não usa
    (r"\bondas?\b", "vocabulário", "'Fase 1 / Fase 2' com público e data, 'rollout progressivo', 'liberar para X%'"),
    (r"\bportao\b|\bportoes\b", "vocabulário", "'ponto de corte', 'bloqueia a virada'"),
    (r"\bmodo sombra\b|\bem sombra\b", "vocabulário", "'rodar como beta', 'rodar em paralelo', 'dual write'"),
    (r"\blaco de\b|\blacos\b", "vocabulário", "'fechar o ciclo', 'feedback'"),
    (r"\bfachada\b", "vocabulário", "'gateway'"),
    (r"\bdecisor\b", "vocabulário", "o nome da pessoa, ou 'bater o martelo'"),
    (r"\btime dono\b", "vocabulário", "'squad responsável', 'responsável'"),
    (r"\bimplanta(r|cao)\b", "vocabulário", "'subir pra prod', 'liberar'"),
    (r"\breversive(l|is)\b", "vocabulário", "'tem rollback', 'desliga a flag sem deploy'"),
    (r"\bcaminho critico\b", "vocabulário", "'blocker', 'bloqueia FT-X'"),
    (r"\borquestr(ar|a|acao|ador)\b", "vocabulário", "'alinhar', ou diga o que o sistema faz"),
    (r"\bentitlements?\b", "vocabulário", "'features que a org tem direito'"),
    (r"\bfranquia\b", "vocabulário", "B2B: 'plano P1–P7', 'assinatura de N créditos'"),
    (r"\bplantao\b", "vocabulário", "'alerta no Slack' e quem olha"),
    (r"\bhml\b", "vocabulário", "'stg' / 'staging' (homologação é a tarefa, não o ambiente)"),
    (r"(?<![.\w])admins?\b(?!\.)", "armadilha", "'Backoffice Jusfy' (painel interno) ou 'usuário principal' (conta do escritório)"),
    (r"\bplano b2b p[1-7]\b", "vocabulário", "P1–P7 é faixa da TR; escritório direto tem 'contrato B2B'"),
]

INTERNOS = [
    (r"\bcaptura(r|s|do|da)?\b", "para o cliente: 'busca', 'processos novos em nome do escritório'"),
    (r"\bimpersonate\b", "termo interno; para o cliente: 'acessamos sua conta para verificar'"),
    (r"\b(feature )?flags?\b|\bff\b", "termo interno; não aparece para o cliente"),
    (r"\bstg\b|\bstaging\b|\bdeploy\b|\bbackfill\b", "termo interno de engenharia"),
    (r"\bchamados?\b", "para o cliente: 'atendimento'"),
    (r"\btenant\b|\borg\b|\bbaas\b|\bmtls\b|\bm2m\b", "termo interno; diga o que é para o cliente"),
    (r"\bchurn(ado|ou)?\b|\bpaywall\b|\blead\b", "termo interno; não vai para o cliente"),
    (r"\b2fa\b", "para o cliente: 'código de acesso'"),
]

DIAS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]

AVISOS = {
    "travessao": "travessão como aparte: use vírgula, parêntese curto ou outra frase",
    "negrito": "negrito demais: deixe só no pedido ou no prazo",
    "emoji_titulo": "emoji em cabeçalho de bloco: tire, ou use um só no título",
    "paragrafo": "parágrafo longo: quebre em frases curtas ou bullets",
    "abertura": "a primeira linha não diz o fato, o pedido ou o objetivo",
    "check": "✅ em toda linha: use lista normal ou uma frase",
    "sem_destinatario": "pedido sem destinatário: marque uma pessoa (@pessoa) e até quando",
    "lacuna_ponto": "lacuna no ponto (dono, data, prazo, problema, ganho ou 1ª frase): pergunte antes de enviar",
    "rascunho": "rascunho: 4+ lacunas; complete antes de enviar",
    "copiado": "repete trecho de um exemplo ou formato da skill: escreva com as suas palavras",
    "fecho": "a mesma frase de fecho em {n} mensagens: virou tique; corte ou diga com as palavras do caso",
}


ESTRITO = False
EXTERNO = False
BLOCOS = False
ANO: int | None = None  # None = ano corrente, ou o seguinte se a data cair 60+ dias antes de hoje
NGRAMAS: set[str] = set()
FONTES: list[set[str]] = []  # por exemplo/padrão: trigramas de radicais de palavras de conteúdo (pega paráfrase)
N = 4  # tamanho do n-grama do detector de cópia
COMUNS = {
    "o", "a", "de", "do", "da", "dos", "das", "que", "e", "em", "no", "na", "nos", "nas", "para", "pra", "com", "por",
    "os", "as", "um", "uma", "se", "ou", "nao", "ao", "aos", "pelo", "pela", "mais", "ja", "so", "ate", "sem", "isso",
    "esse", "essa", "este", "esta", "aqui", "voce", "gente", "como", "quando", "foi", "ser", "tem", "sao", "seu", "sua",
}
# fechos que viram tique quando aparecem em 3+ mensagens (--blocos)
FECHOS = [
    (r"\baqui na thread\b", "aqui na thread"),
    (r"\bsegue como hoje\b|\bcontinua sem aviso\b|\bnao muda(m)?\b|\bnada muda\b", "o que não muda"),
    (r"\bcombinado\?", "combinado?"),
]
PONTO = (r"@\s*<[^>]*>|\b(ate|a partir de|desde|vale|comeca em|prazo[^:]{0,20}:|volume:|problema:|ganho:|dono:)"
         r"\s*\(?<[^>]*>")
PEDIDO = (r"\b(consegue|conseguem|pode|podem|poderia|poderiam|da pra|da para|preciso que|precisamos que|alguem"
          r"|voce \w+|(?!(?:quem|tambem|alem|porem|ninguem|ordem|item|homem|nuvem|contem)\b)\w{2,}(?<!g)em)\b.*\?\s*$")


def _skill(*partes: str) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", *partes)


def _ler(caminho: str) -> str:
    try:
        with open(caminho, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def _blocos_codigo(texto: str) -> list[str]:
    return re.findall(r"^```[^\n]*\n(.*?)^```", texto, flags=re.S | re.M)


def radicais(texto: str) -> set[str]:
    """Trigramas de radicais (5 letras) das palavras de conteúdo: pega cópia com uma palavra trocada a cada 4."""
    p = [w[:5] for w in re.findall(r"[a-z]+", re.sub(r"<[^>]*>", " ", normalizar(texto))) if len(w) > 2 and w not in COMUNS]
    return {" ".join(p[i:i + 3]) for i in range(len(p) - 2)}


def carregar_ngramas() -> None:
    """Fontes do detector de cópia: citações > de exemplos.md, blocos ``` de SKILL.md e os padrões bons
    (blocos ``` da seção 4) de texto-para-cliente.md."""
    NGRAMAS.clear()
    FONTES.clear()
    blocos: list[str] = []
    atual: list[str] = []
    for l in _ler(_skill("references", "exemplos.md")).splitlines() + [""]:
        if l.lstrip().startswith(">"):
            atual.append(l.lstrip()[1:])
        elif atual:
            blocos.append("\n".join(atual))
            atual = []
    blocos += _blocos_codigo(_ler(_skill("SKILL.md")))
    cliente = _ler(_skill("references", "texto-para-cliente.md"))
    m = re.search(r"^## 4\..*?(?=^## 5\.|\Z)", cliente, flags=re.S | re.M)
    if m:
        blocos += ["\n".join(l.split("←")[0] for l in b.splitlines()) for b in _blocos_codigo(m.group(0))]
    FONTES.extend(r for r in (radicais(b) for b in blocos) if r)
    for linha in (l for b in blocos for l in b.splitlines()):
        p = re.findall(r"\w+", normalizar(linha))
        for i in range(len(p) - N + 1):
            g = p[i:i + N]
            if sum(w not in COMUNS for w in g) >= 3:
                NGRAMAS.add(" ".join(g))


def pascoa(ano: int) -> datetime.date:
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 19 * l) // 433
    mes = (h + l - 7 * m + 90) // 25
    return datetime.date(ano, mes, (h + l - 7 * m + 33 * mes + 19) % 32)


def feriados(ano: int) -> dict[datetime.date, str]:
    fixos = {(1, 1): "Confraternização", (21, 4): "Tiradentes", (1, 5): "Dia do Trabalho", (7, 9): "Independência",
             (12, 10): "Nossa Senhora Aparecida", (2, 11): "Finados", (15, 11): "Proclamação da República",
             (20, 11): "Consciência Negra", (25, 12): "Natal"}
    f = {datetime.date(ano, m, d): nome for (d, m), nome in fixos.items()}
    p = pascoa(ano)
    for delta, nome in ((-48, "Carnaval"), (-47, "Carnaval"), (-2, "Sexta-feira Santa"), (60, "Corpus Christi")):
        f[p + datetime.timedelta(days=delta)] = nome
    return f


def ano_da_data(d: int, mes: int) -> int:
    if ANO is not None:
        return ANO
    hoje = datetime.date.today()
    try:
        if datetime.date(hoje.year, mes, d) < hoje - datetime.timedelta(days=60):
            return hoje.year + 1
    except ValueError:
        pass
    return hoje.year


def normalizar(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def checar(texto: str) -> list[dict]:
    achados: list[dict] = []
    linhas = texto.splitlines()
    desligado = False
    for n, linha in enumerate(linhas, 1):
        if "checar: off" in linha:
            desligado = True
        if "checar: on" in linha:
            desligado = False
            continue
        if desligado or linha.strip().startswith("```"):
            continue
        alvo = linha if ESTRITO else re.sub(r"`[^`]*`|\"[^\"]*\"|“[^”]*”|'[^'\n]{3,}'", lambda m: " " * len(m.group(0)), linha)
        norm = normalizar(alvo)
        for padrao, cat, sug in TERMOS:
            for m in re.finditer(padrao, norm):
                achados.append({"linha": n, "trecho": linha[m.start():m.end()] or m.group(0), "tipo": cat, "sugestao": sug})
        if re.search(r"\s—\s|\s–\s", linha):
            achados.append({"linha": n, "trecho": "—", "tipo": "estrutura", "sugestao": AVISOS["travessao"]})
        if len(re.findall(r"\*\*[^*]+\*\*|(?<!\*)\*[^*\s][^*]*\*(?!\*)", linha)) >= 4:
            achados.append({"linha": n, "trecho": "**", "tipo": "formato", "sugestao": AVISOS["negrito"]})
        farol = re.match(r"^\s*([\U0001F7E0-\U0001F7EB⚪⚫✅➡]|:(large_)?(green|yellow|red|orange)_circle:|:white_check_mark:)", linha)
        if not farol and re.match(r"^\s*(#+\s*)?(\*\*)?(:[a-z0-9_+-]+:|[\U0001F300-\U0001FAFF☀-➿])\s*\S", linha) and len(linha) < 80:
            achados.append({"linha": n, "trecho": linha.strip()[:40], "tipo": "formato", "sugestao": AVISOS["emoji_titulo"]})
        if EXTERNO:
            for padrao, sug in INTERNOS:
                for m in re.finditer(padrao, norm):
                    achados.append({"linha": n, "trecho": linha[m.start():m.end()], "tipo": "jargão interno", "sugestao": sug})
        for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", linha):
            d, mes, ano = int(m.group(1)), int(m.group(2)), m.group(3)
            if not (1 <= d <= 31 and 1 <= mes <= 12):
                continue
            ano = int(ano) + (2000 if ano and len(ano) == 2 else 0) if ano else ano_da_data(d, mes)
            try:
                data = datetime.date(ano, mes, d)
                wd = data.weekday()
            except ValueError:
                achados.append({"linha": n, "trecho": m.group(0), "tipo": "data", "sugestao": "data inválida"})
                continue
            perto = normalizar(linha[max(0, m.start() - 25): m.end() + 25])
            citado = next((i for i, dia in enumerate(DIAS) if re.search(r"\b" + dia, perto)), None)
            if citado is not None and citado != wd:
                achados.append({"linha": n, "trecho": m.group(0), "tipo": "data", "sugestao": f"{m.group(0)}/{ano} é {DIAS[wd]}, não {DIAS[citado]}"})
            elif citado is None and wd >= 5:
                achados.append({"linha": n, "trecho": m.group(0), "tipo": "data", "sugestao": f"{m.group(0)}/{ano} cai num {DIAS[wd]}: é isso mesmo?"})
            elif data in feriados(ano):
                achados.append({"linha": n, "trecho": m.group(0), "tipo": "data", "sugestao": f"{m.group(0)}/{ano} é feriado ({feriados(ano)[data]}): é isso mesmo?"})
        if len(linha.split()) > 70:
            achados.append({"linha": n, "trecho": linha[:40] + "…", "tipo": "formato", "sugestao": AVISOS["paragrafo"]})
    checks = sum(1 for l in linhas if "✅" in l or ":white_check_mark:" in l)
    if checks >= 4:
        achados.append({"linha": 0, "trecho": f"{checks} linhas com ✅", "tipo": "formato", "sugestao": AVISOS["check"]})
    blocos = [(0, linhas)]
    if BLOCOS:
        blocos, inicio, atual = [], 0, []
        for i, l in enumerate(linhas):
            if re.match(r"^\s*(---+|##+\s)", l):
                if atual:
                    blocos.append((inicio, atual))
                inicio, atual = i + 1, []
            else:
                atual.append(l)
        if atual:
            blocos.append((inicio, atual))
    fechos: dict[str, list[int]] = {}
    for inicio, bl in blocos:
        uteis = [l for l in bl if l.strip()]
        if not uteis:
            continue
        primeira = uteis[0]
        np = normalizar(primeira)
        if (re.match(r"^\s*(oi|ola|hey|bom dia|boa tarde|boa noite|fala|salve)\b.{0,40}[,!.]?\s*$", np) and not EXTERNO) or re.search(r"tudo bem( por ai)?\??", np):
            achados.append({"linha": inicio + bl.index(primeira) + 1, "trecho": primeira.strip()[:40], "tipo": "estrutura", "sugestao": AVISOS["abertura"]})
        texto_bl = "\n".join(bl)
        pedido = any(re.search(PEDIDO, normalizar(l)) for l in bl)
        destinatario = re.search(r"@\w|\b(squad|time) \w+,", normalizar(texto_bl))
        if pedido and not destinatario and not EXTERNO:
            achados.append({"linha": inicio + 1, "trecho": "(bloco)", "tipo": "pedido", "sugestao": AVISOS["sem_destinatario"]})
        for l in bl:
            nl = normalizar(l).replace("*", "")
            if re.search(r"<\?>|<[^>\s]{1,20}>", l) and (l is primeira or re.search(PONTO, nl)
                                                         or re.search(r"respons|problema|ganho|preciso|dono", nl)):
                achados.append({"linha": inicio + bl.index(l) + 1, "trecho": l.strip()[:40], "tipo": "lacuna", "sugestao": AVISOS["lacuna_ponto"]})
        lacunas = texto_bl.count("<?>")
        if lacunas >= 4:
            achados.append({"linha": inicio + 1, "trecho": f"{lacunas} lacunas <?>", "tipo": "lacuna", "sugestao": AVISOS["rascunho"]})
        palavras = re.findall(r"\w+", normalizar(texto_bl))
        copiados = []
        for i in range(len(palavras) - N + 1):
            g = " ".join(palavras[i:i + N])
            if g in NGRAMAS and g not in copiados:
                copiados.append(g)
        if not copiados:
            meus = radicais(texto_bl)
            parecidos = max((meus & f for f in FONTES), key=len, default=set())
            if len(parecidos) >= 2:
                copiados = sorted(parecidos)
        if copiados:
            achados.append({"linha": inicio + 1, "trecho": " | ".join(copiados[:3]) + (f" (+{len(copiados) - 3})" if len(copiados) > 3 else ""),
                            "tipo": "modelo copiado", "sugestao": AVISOS["copiado"]})
        if BLOCOS:
            fim = normalizar("\n".join(uteis[-2:]))
            for padrao, nome in FECHOS:
                if re.search(padrao, fim):
                    fechos.setdefault(nome, []).append(inicio + 1)
    for nome, onde in fechos.items():
        if len(onde) >= 3:
            achados.append({"linha": onde[0], "trecho": nome, "tipo": "fecho repetido", "sugestao": AVISOS["fecho"].format(n=len(onde))})
    return achados


def main() -> int:
    global ESTRITO, EXTERNO, BLOCOS, ANO
    ESTRITO = "--estrito" in sys.argv
    EXTERNO = "--externo" in sys.argv
    BLOCOS = "--blocos" in sys.argv
    for a in sys.argv:
        if a.startswith("--ano="):
            ANO = int(a.split("=", 1)[1])
    args = [a for a in sys.argv[1:] if not a.startswith("--")] + (["-"] if "-" in sys.argv[1:] else [])
    args = list(dict.fromkeys(args))
    carregar_ngramas()
    como_json = "--json" in sys.argv
    if not args:
        print(__doc__)
        return 2
    total = []
    for a in args:
        texto = sys.stdin.read() if a == "-" else _ler(a)
        for x in checar(texto):
            x["arquivo"] = a
            total.append(x)
    if como_json:
        print(json.dumps(total, ensure_ascii=False, indent=2))
    else:
        for x in total:
            print(f"{x['arquivo']}:{x['linha']}: [{x['tipo']}] '{x['trecho']}' → {x['sugestao']}")
        print(f"\n{len(total)} sinal(is). Um sinal é dica, não regra: leia o trecho e decida." if total else "Nenhum sinal encontrado.")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
