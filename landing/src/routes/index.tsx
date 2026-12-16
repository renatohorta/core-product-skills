import { createFileRoute } from "@tanstack/react-router";
import { Logo, LogoMark } from "@/components/Logo";
import { Reveal } from "@/components/Reveal";
import { ThemeToggle } from "@/components/ThemeToggle";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Core Product — Core Product Skills para a comunidade" },
      {
        name: "description",
        content:
          "A Core Product oferece à comunidade o Core Product Skills: o RUP dentro do agente de código que você já usa. Open source, MIT.",
      },
      { property: "og:image", content: "https://coreproduct.io/og.png" },
    ],
  }),
  component: Index,
});

const GITHUB = "https://github.com/renatohorta/core-product-skills";

const stats = [
  ["21", "skills"],
  ["9", "disciplinas RUP"],
  ["21", "papéis"],
  ["990+", "testes automatizados"],
  ["0", "dependências e API keys"],
] as const;

const problems = [
  ["Requisitos no chat", "O que foi combinado fica na conversa e morre com a sessão. Na próxima, o agente recomeça do zero."],
  ["Testes que não provam nada", "assert True passa, a cobertura sobe e o bug continua lá."],
  ["Correções sem causa raiz", "O sintoma some, a causa fica, e o mesmo bug volta em outra tela."],
  ["Decisões que ninguém escreveu", "Meses depois ninguém sabe por que o sistema é do jeito que é."],
] as const;

const flow = [
  ["cp-discover", "Conversa guiada: problema, usuários, objetivos, o que fica de fora. Você confirma antes de registrar."],
  ["cp-requirements", "Visão, casos de uso, requisitos suplementares e glossário."],
  ["cp-backlog", "Épicos, histórias e tarefas com critérios rastreáveis."],
  ["cp-build", "TDD de verdade: teste vermelho primeiro, depois verde, com evidência registrada."],
  ["cp-review", "Dois veredictos: entregou o que o card pede? A qualidade é boa?"],
  ["cp-debug", "Reproduz, teste de regressão, causa raiz com evidência, só então a correção."],
] as const;

const evidence = [
  ["Entrega recusada sem prova", "Teste trivial, sem vínculo com critério ou sem evidência de falha antes da correção: rejeitado."],
  ["“Não consegui verificar” nunca vira aprovação", "A revisão separa spec de qualidade. O que não foi checado vira questão aberta."],
  ["Testes que pegam bugs", "A auditoria de mutação mede se os testes notam uma linha errada. 96% de cobertura pegou só 76% dos mutantes."],
  ["Nenhum módulo sem veredicto", "Cada módulo é auditado, dispensado com motivo, bloqueado ou mostrado como nunca auditado."],
] as const;

const execution = ["cp-context", "cp-discover", "cp-backlog", "cp-build", "cp-debug", "cp-review", "cp-operation-pentest", "cp-ui", "cp-writing", "cp-operation-devreview", "cp-analytics", "cp-product-marketing"];
const rup = ["cp-orchestrator", "cp-environment", "cp-business-modeling", "cp-requirements", "cp-analysis-design", "cp-implementation", "cp-test", "cp-ccm", "cp-deployment"];

const changelog = [
  ["2026-12-16", "16 dez 2026", "Lançamento, campanhas e dados de onde eles estão", "Nova skill de product marketing: plano de lançamento de um produto ou de uma feature, e de campanhas de engajamento e ativação, dentro e fora do produto. O que precisa existir dentro do produto (aviso, tour, banner, changelog) vira cards no backlog. A análise passa a ler Google Sheets e Metabase, só leitura e com aprovação do dono da fonte, e cada número vem com a origem e a data. Um estudo pode terminar enviando o insight de volta para a descoberta."],
  ["2026-12-15", "15 dez 2026", "Medir o resultado e verificar com o app rodando", "Nova skill de análise: calcula o tamanho de um teste A/B, lê o resultado e explica por que uma métrica mudou, separando o que veio de mudança de público do que veio de desempenho de cada segmento. A revisão passa a poder exigir prova do app funcionando (print, vídeo ou log) antes de aprovar. Pedidos avulsos ganham triagem com prioridade, e dá para auditar o contexto que os agentes leem do projeto."],
  ["2026-12-14", "14 dez 2026", "Entregas com menos retrabalho", "As skills de construção, correção e revisão passaram a reaproveitar o que o projeto já tem antes de criar algo novo. Elas também registram os atalhos tomados e o que ficou de fora, então quem revisa vê o que foi deixado de lado. O conjunto agora também é testado no Windows."],
  ["2026-12-11", "9 a 11 dez 2026", "Do Jira para o GitHub", "Os cards do backlog podem virar tarefas no GitHub, com a coluna do quadro no Projects, e voltar de lá. Também dá para importar um export do Jira, só com os cards em aberto se preferir: milhares de cards em segundos. O time acompanha o trabalho no GitHub, sem outra ferramenta."],
  ["2026-12-10", "10 dez 2026", "Textos claros e conjunto sob controle", "Nova skill de escrita: descrições de card, relatórios de bug, resumos de entrega e comunicados com o ponto principal primeiro, responsável e prazo, e uma checagem de texto com cara de máquina. Cada skill passa por validação automática antes de entrar, e o conjunto chegou a 19 skills."],
  ["2026-12-08", "3 a 8 dez 2026", "Avaliação de desenvolvedores pelos PRs", "A partir dos PRs abertos em uma organização do GitHub, a skill gera a avaliação de cada pessoa, mês a mês: qualidade, testes, revisão e segurança de operação. Cada avaliação vira devolutiva e plano de desenvolvimento. Cobre o ano inteiro e só lê o GitHub."],
  ["2026-11-19", "19 nov 2026", "Segurança e interface entram no processo", "Nova auditoria de segurança do código, com 17 tipos de falha. Cada achado confirmado vira um bug no backlog, e a skill mede acertos e falsos alarmes. Outra skill escolhe o design system antes do código e confere acessibilidade e responsividade depois."],
  ["2026-11-16", "16 nov 2026", "Aprovação só com prova", "Entrega sem evidência passa a ser recusada. A auditoria de testes fecha módulo a módulo: cada módulo recebe um veredicto, é dispensado com motivo ou aparece como nunca auditado."],
  ["2026-11-04", "3 e 4 nov 2026", "Nova base: o processo RUP completo", "O conjunto foi refeito em torno do RUP: descoberta, requisitos, backlog, construção, correção e revisão. O agente que você já usa é o modelo, sem chave de API, e tudo fica registrado em .context/ só depois da sua autorização. Uma skill mede se os testes valem algo, e o orquestrador vira a porta de entrada: você pede em palavras simples. Licença MIT."],
  ["2026-08-18", "ago a out 2026", "Origem", "O projeto nasceu em 18 de agosto de 2026 como uma fábrica de software baseada em agentes. Em setembro ganhou versão em inglês e, em outubro, passou a seguir o RUP."],
] as const;

const faq = [
  ["Precisa de API key ou chama algum modelo?", "Não. As skills são scripts Python que imprimem pacotes de trabalho e validam documentos. O agente que você já usa escreve, com a própria sessão e contexto."],
  ["O que ele escreve no meu projeto?", "Só a pasta .context/, e só depois da sua autorização. Documentos curados nunca são sobrescritos."],
  ["Com quais agentes funciona?", "Claude Code e Hermes têm instalação pronta. Kiro usa o mesmo formato de pasta. Qualquer agente que leia skills em markdown deve funcionar."],
  ["Substitui o Jira?", "Substitui o fluxo de cards e documentos: board, histórico, critérios e revisão vivem em arquivos no GitHub. Não substitui notificações ou SLAs."],
  ["Qual a licença?", "MIT. Créditos de terceiros estão no arquivo NOTICE."],
] as const;

function Eyebrow({ children }: { children: string }) {
  return <p className="font-mono text-xs uppercase tracking-[0.2em] text-primary">{children}</p>;
}

function Index() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="sticky top-0 z-20 border-b border-border/70 bg-background/80 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <a href="#top"><Logo /></a>
          <nav className="hidden gap-8 text-sm text-muted-foreground md:flex">
            <a href="#como" className="hover:text-foreground">Como funciona</a>
            <a href="#skills" className="hover:text-foreground">Skills</a>
            <a href="#changelog" className="hover:text-foreground">Changelog</a>
            <a href="#faq" className="hover:text-foreground">FAQ</a>
          </nav>
          <div className="flex items-center gap-3"><ThemeToggle /><a href="#instalar" className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:opacity-90">Instalar</a></div>
        </div>
      </header>

      <main id="top">
        <section className="relative overflow-hidden border-b border-border">
          <div className="relative mx-auto max-w-6xl px-6 pb-20 pt-20 md:pt-28">
            <span className="reveal is-shown inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1 font-mono text-xs text-muted-foreground">
              <span className="h-1.5 w-1.5 rounded-full bg-primary" /> A Core Product apresenta · Open source · MIT
            </span>
            <h1 className="mt-8 max-w-4xl font-display text-5xl font-semibold leading-[1.02] tracking-tight md:text-7xl">
              Seu agente de código, com um <span className="text-primary">processo de engenharia</span> de verdade.
            </h1>
            <p className="mt-6 max-w-2xl text-lg text-muted-foreground">
              O <strong className="text-foreground">Core Product Skills</strong> é a contribuição da Core Product para a comunidade: leva o RUP para o agente que você já usa — Claude Code, Kiro e Hermes. Cada etapa deixa um documento validado no seu repositório, e nada é aprovado sem evidência.
            </p>
            <div className="mt-10 flex flex-wrap gap-3">
              <a href="#instalar" className="rounded-md bg-primary px-6 py-3 font-semibold text-primary-foreground transition-transform hover:-translate-y-0.5 hover:scale-105 active:scale-95">Instalar em 1 minuto</a>
              <a href={GITHUB} target="_blank" rel="noreferrer" className="rounded-md border border-border bg-card px-6 py-3 font-semibold hover:bg-accent">Ver no GitHub</a>
            </div>
            <dl className="mt-16 grid grid-cols-2 gap-px overflow-hidden rounded-xl border border-border bg-border sm:grid-cols-5">
              {stats.map(([n, l], i) => (
                <div key={l} className="stat-cycle group bg-card p-5" style={{ animationDelay: `${i * 1.2}s` }}>
                  <dt className="stat-cycle-num font-display text-3xl font-semibold origin-left" style={{ animationDelay: `${i * 1.2}s` }}>{n}</dt>
                  <dd className="mt-1 text-sm text-muted-foreground">{l}</dd>
                </div>
              ))}
            </dl>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-6 py-24">
          <Eyebrow>O problema</Eyebrow>
          <h2 className="mt-3 max-w-3xl font-display text-4xl font-semibold tracking-tight">Agentes escrevem código rápido. O que some é o processo.</h2>
          <div className="mt-12 grid gap-4 md:grid-cols-2">
            {problems.map(([t, d], i) => (
              <Reveal key={t} delay={i * 100}>
              <article className="h-full rounded-xl border border-border bg-card p-6 transition-transform duration-300 hover:-translate-y-1.5 hover:-rotate-1 hover:border-primary/60">
                <h3 className="font-display text-xl font-semibold">{t}</h3>
                <p className="mt-2 text-muted-foreground">{d}</p>
              </article>
              </Reveal>
            ))}
          </div>
        </section>

        <section id="como" className="border-y border-border bg-card/40">
          <div className="mx-auto grid max-w-6xl gap-12 px-6 py-24 lg:grid-cols-2">
            <div>
              <Eyebrow>Como funciona</Eyebrow>
              <h2 className="mt-3 font-display text-4xl font-semibold tracking-tight">O agente continua sendo o modelo. A skill cuida do processo.</h2>
              <ol className="mt-10 space-y-6">
                {[["Pacote de trabalho", "O script imprime os papéis, os artefatos exigidos e o contexto já registrado."], ["O agente escreve", "Com a conversa e o código que já conhece, escreve o documento no formato pedido."], ["Valida e registra", "O script confere cada seção, recusa o incompleto e grava em .context/ com log."]].map(([t, d], i) => (
                  <li key={t} className="grid grid-cols-[auto_minmax(0,1fr)] gap-4">
                    <span className="flex h-9 w-9 items-center justify-center rounded-md border border-primary/40 font-mono text-sm text-primary">0{i + 1}</span>
                    <div><h3 className="font-semibold">{t}</h3><p className="text-muted-foreground">{d}</p></div>
                  </li>
                ))}
              </ol>
            </div>
            <pre className="self-center overflow-x-auto rounded-xl border border-border bg-background p-6 font-mono text-sm leading-relaxed text-muted-foreground">
<span className="text-primary">$</span> cp-build --start TK-012{"\n"}  <span className="opacity-60"># pacote: cartão, critérios, regras de TDD</span>{"\n"}  ... o agente escreve o teste, vê falhar,{"\n"}      implementa, vê passar ...{"\n\n"}<span className="text-primary">$</span> cp-build --finish TK-012 --delivery entrega.md{"\n"}<span className="text-destructive">Delivery rejected:</span> TK-012 tests/test_login.py{"\n"}  ::test_ok has no red evidence{"\n"}<span className="text-primary">$</span> <span className="animate-blink">▍</span>
            </pre>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-6 py-24">
          <Eyebrow>Da ideia à entrega</Eyebrow>
          <h2 className="mt-3 max-w-3xl font-display text-4xl font-semibold tracking-tight">Etapas que deixam rastro.</h2>
          <ol className="mt-12 grid gap-px overflow-hidden rounded-xl border border-border bg-border md:grid-cols-3">
            {flow.map(([n, d], i) => (
              <li key={n} className="group bg-background p-6 transition-colors hover:bg-card">
                <span className="font-mono text-xs text-muted-foreground">{String(i + 1).padStart(2, "0")}</span>
                <h3 className="mt-2 font-mono font-medium text-primary transition-transform group-hover:translate-x-2">{n}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{d}</p>
              </li>
            ))}
          </ol>
        </section>

        <section className="border-y border-border bg-card/40">
          <div className="mx-auto max-w-6xl px-6 py-24">
            <Eyebrow>Evidência, não promessa</Eyebrow>
            <div className="mt-10 grid gap-8 md:grid-cols-2">
              {evidence.map(([t, d], i) => (
                <Reveal key={t} delay={i * 120} className="border-l-2 border-primary pl-5">
                  <h3 className="font-display text-xl font-semibold">{t}</h3>
                  <p className="mt-2 text-muted-foreground">{d}</p>
                </Reveal>
              ))}
            </div>
          </div>
        </section>

        <section id="skills" className="mx-auto max-w-6xl px-6 py-24">
          <Eyebrow>Catálogo</Eyebrow>
          <h2 className="mt-3 font-display text-4xl font-semibold tracking-tight">21 skills, uma instalação.</h2>
          <div className="mt-12 grid gap-6 md:grid-cols-2">
            {[["Execução", execution], ["Documentos RUP", rup]].map(([t, list]) => (
              <div key={t as string} className="rounded-xl border border-border bg-card p-6">
                <h3 className="font-display text-lg font-semibold">{t as string} <span className="text-muted-foreground">({(list as string[]).length})</span></h3>
                <ul className="mt-4 flex flex-wrap gap-2">
                  {(list as string[]).map((s) => (
                    <li key={s} className="hover-wiggle cursor-default rounded-md border border-border bg-background px-2.5 py-1 font-mono text-xs transition-colors hover:border-primary hover:text-primary">{s}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>

        <section id="changelog" className="border-y border-border bg-card/40">
          <div className="mx-auto max-w-6xl px-6 py-24">
            <Eyebrow>Changelog</Eyebrow>
            <h2 className="mt-3 max-w-3xl font-display text-4xl font-semibold tracking-tight">O que mudou desde a criação.</h2>
            <div className="mt-12 space-y-10 border-l border-border pl-8">
              {changelog.map(([iso, label, title, text], i) => (
                <Reveal key={title} delay={i * 60}>
                  <article className="relative">
                    <span className="absolute -left-[2.45rem] top-1.5 h-2.5 w-2.5 rounded-full bg-primary" aria-hidden="true" />
                    <time dateTime={iso} className="font-mono text-xs uppercase tracking-[0.15em] text-muted-foreground">{label}</time>
                    <h3 className="mt-1 font-display text-xl font-semibold">{title}</h3>
                    <p className="mt-2 max-w-3xl text-muted-foreground">{text}</p>
                  </article>
                </Reveal>
              ))}
            </div>
          </div>
        </section>

        <section id="instalar" className="border-y border-border bg-primary text-primary-foreground">
          <div className="mx-auto grid max-w-6xl gap-10 px-6 py-20 lg:grid-cols-2 lg:items-center">
            <div>
              <h2 className="font-display text-4xl font-semibold tracking-tight">Instale em um minuto.</h2>
              <p className="mt-4 opacity-80">Precisa de Python 3.10+ e git. No Claude Code, são duas linhas e o plugin traz as 21 skills e um revisor independente. Em outro agente, clone o repositório e rode o script. Depois abra uma nova sessão e digite <code className="font-mono">/cp-</code> para ver as skills, ou peça em palavras simples.</p>
            </div>
            <div className="grid gap-4">
              <div>
                <p className="mb-2 font-mono text-xs uppercase tracking-[0.15em] opacity-80">Claude Code (plugin)</p>
                <pre className="overflow-x-auto rounded-xl bg-background p-6 font-mono text-sm leading-relaxed text-foreground">
/plugin marketplace add renatohorta/core-product-skills{"\n"}/plugin install core-product-skills@core-product
                </pre>
              </div>
              <div>
                <p className="mb-2 font-mono text-xs uppercase tracking-[0.15em] opacity-80">Kiro, Hermes ou Claude Code (clone)</p>
                <pre className="overflow-x-auto rounded-xl bg-background p-6 font-mono text-sm leading-relaxed text-foreground">
git clone {GITHUB}.git{"\n"}cd core-product-skills{"\n"}bash scripts/install.sh --claude
                </pre>
              </div>
            </div>
          </div>
        </section>

        <section id="faq" className="mx-auto max-w-3xl px-6 py-24">
          <Eyebrow>Perguntas frequentes</Eyebrow>
          <div className="mt-8 divide-y divide-border border-y border-border">
            {faq.map(([q, a]) => (
              <details key={q} className="group py-5">
                <summary className="flex cursor-pointer list-none items-center justify-between gap-4 font-semibold">
                  {q}<span className="font-mono text-primary transition-transform group-open:rotate-45">+</span>
                </summary>
                <p className="mt-3 text-muted-foreground">{a}</p>
              </details>
            ))}
          </div>
        </section>
      </main>

      <footer className="border-t border-border">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-6 py-10 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-3">
            <LogoMark className="h-7 w-7 text-foreground" />
            <p className="text-sm text-muted-foreground">© Core Product. Core Product Skills é open source sob licença MIT.</p>
          </div>
          <a href={GITHUB} target="_blank" rel="noreferrer" className="text-sm text-muted-foreground hover:text-foreground">GitHub</a>
        </div>
      </footer>
    </div>
  );
}
