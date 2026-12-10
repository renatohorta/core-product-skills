/* Core Product Skills: language switch (PT-BR default, EN on demand) and the copy button.
   No network, no tracking. The Portuguese text lives in the HTML so crawlers and no-JS readers get it. */
(function () {
  "use strict";

  const EN = {
  "skip": "Skip to content",
  "nav.how": "How it works",
  "nav.pipeline": "Pipeline",
  "nav.skills": "Skills",
  "nav.install": "Install",
  "nav.faq": "FAQ",
  "hero.eyebrow": "Open source · MIT · Claude Code, Kiro and Hermes",
  "hero.title": "Your coding agent, with a real engineering process.",
  "hero.lead": "Core Product Skills brings the RUP into the agent you already use. From the first conversation to the reviewed delivery, every step leaves a validated document in your repository, and nothing is approved without evidence.",
  "hero.cta1": "Install in 1 minute",
  "hero.cta2": "View on GitHub",
  "fact.skills": "skills",
  "fact.disciplines": "RUP disciplines",
  "fact.roles": "roles",
  "fact.tests": "automated tests",
  "fact.deps": "dependencies and API keys",
  "problem.title": "Agents write code fast. The process is what disappears.",
  "problem.1.t": "Requirements in the chat",
  "problem.1.p": "What was agreed stays in the conversation and dies with the session. In the next one, the agent starts over.",
  "problem.2.t": "Tests that prove nothing",
  "problem.2.p": "<code>assert True</code> passes, coverage goes up and the bug is still there.",
  "problem.3.t": "Fixes without a root cause",
  "problem.3.p": "The symptom goes away, the cause stays, and the same bug comes back on another screen.",
  "problem.4.t": "Decisions nobody wrote down",
  "problem.4.p": "Months later nobody knows why the system is the way it is.",
  "how.title": "The agent is still the model. The skill takes care of the process.",
  "how.sub": "No skill calls a model. They hand over the plan, validate what your agent wrote and record the result.",
  "how.1.t": "Work packet",
  "how.1.p": "The script prints the roles, the required artifacts and the context already recorded in the project.",
  "how.2.t": "The agent writes",
  "how.2.p": "Your agent, with the conversation and the code it already knows, writes the document in the requested format.",
  "how.3.t": "Validate and record",
  "how.3.p": "The script checks every section, refuses what is incomplete and writes to <code>.context/</code> with a log.",
  "pipe.title": "From idea to delivery, in steps that leave a trail.",
  "pipe.sub": "You describe what you want in plain words. The orchestrator picks the right skill and follows the chain, stopping only where it needs you.",
  "pipe.1": "Guided conversation: problem, users, goals, what stays out. You confirm before anything is recorded.",
  "pipe.2": "Vision, use cases, supplementary requirements and glossary.",
  "pipe.3": "Epics, stories and tasks with traceable criteria. You confirm the cards.",
  "pipe.4": "Real TDD: red test first, then green, with the evidence recorded.",
  "pipe.5": "Two verdicts: did it deliver what the card asks? Is the quality good?",
  "pipe.6": "Bug: reproduce, regression test, root cause with evidence, only then the fix.",
  "proof.title": "Evidence, not promises.",
  "proof.1.t": "A delivery is refused without proof",
  "proof.1.p": "Trivial test, no link to a criterion, or no evidence it failed before the fix: rejected. A delivery must bring the command, result and commit of the green run.",
  "proof.2.t": "“I could not verify” never becomes an approval",
  "proof.2.p": "The review separates spec from quality. What the reviewer could not check is recorded as an open question.",
  "proof.3.t": "Tests that catch bugs",
  "proof.3.p": "The mutation audit measures whether the tests notice a wrong line. In a real project, 96% line coverage caught only 76% of the mutants.",
  "proof.4.t": "No module without a verdict",
  "proof.4.p": "Test and security audits have a closure: each module is audited, waived with a reason, blocked, or shown as never audited.",
  "skills.title": "skills, one install.",
  "skills.exec": "Execution",
  "s.context": "Authorizes and prepares the project's <code>.context/</code> folder.",
  "s.discover": "Discovery conversation before building.",
  "s.backlog": "Epics, stories, tasks, releases, roadmap and board.",
  "s.build": "Implements a task with TDD and delivers with evidence.",
  "s.debug": "A bug with its root cause recorded before the fix.",
  "s.review": "Review with a spec verdict and a quality verdict.",
  "s.pentest": "Security audit of your own code, one bug per confirmed finding.",
  "s.ui": "A design system chosen by a person and a UI audit (accessibility, responsive).",
  "s.writing": "Text that says who does what: point first, owner and date, and a check for filler (PT and EN).",
  "s.devreview": "Evaluates devs from the PRs of an org or repo, local and read-only.",
  "skills.docs": "RUP documents",
  "s.orchestrator": "The front door: routes the request, plans and estimates.",
  "s.environment": "Process, guidelines and Development Case.",
  "s.business": "Business vision and model.",
  "s.requirements": "Vision, use cases, SRS and glossary.",
  "s.design": "Architecture, design, interface and data.",
  "s.implementation": "Integration plan and builds.",
  "s.test": "Test plan and the audit of how much the tests are worth.",
  "s.ccm": "Configuration, baselines and change requests.",
  "s.deployment": "Deployment plan, release notes and manuals.",
  "team.title": "For the team: cards and documents become files on GitHub.",
  "team.p1": "Epics, stories, tasks and bugs are <code>.md</code> files versioned with the code. The column is the folder, the history is <code>git log</code> and the review is the pull request.",
  "team.p2": "People and agents produce the same documents, in the same format, validated by script. A simple way to standardize the work without one more tool.",
  "dev.eyebrow": "New",
  "dev.title": "Developer evaluation from PRs, with evidence and care.",
  "dev.p1": "Point it at an organization or a repository and get, in local files, a picture of each person: correctness, tests, scope and, with a sample of PRs read, operational safety and discipline.",
  "dev.l1": "Read-only on GitHub: nothing is commented, labeled or reviewed.",
  "dev.l2": "Scores from 1 to 5 by rate and weighted by volume, so whoever ships more is not punished.",
  "dev.l3": "The PR reader does not know who wrote it. Serious findings go through a second pass that tries to refute them.",
  "dev.l4": "No ranking by default, reports only on your machine, contestation recorded. Feedback, never the only criterion for promotion.",
  "dev.m1": "overall score",
  "dev.m2": "PRs without incident",
  "dev.m3": "confidence",
  "dev.m4": "Correctness",
  "dev.m5": "Tests",
  "dev.m6": "Scope",
  "dev.m7": "Operations",
  "dev.cap": "Illustration with made-up data.",
  "inst.title": "Install in one minute.",
  "inst.sub": "You need Python 3.10 or newer, git and bash (on Windows, Git Bash).",
  "inst.copy": "Copy",
  "inst.p": "Open a new session and type <code>/cp-</code> to see the skills. For Hermes use <code>--hermes</code>; for Kiro, point <code>CLAUDE_SKILLS_DIR</code> at <code>~/.kiro/skills</code>. Then just ask in plain words: “I want Google login”, “checkout is broken”, “review TK-012”.",
  "faq.title": "Frequently asked questions",
  "faq.1.q": "Does it need an API key or call any model?",
  "faq.1.a": "No. The skills are plain Python scripts that print work packets and validate documents. The agent you already use writes, with its own session and context.",
  "faq.2.q": "What does it write into my project?",
  "faq.2.a": "Only the <code>.context/</code> folder, and only after you authorize it. Curated documents are never overwritten, and the skills run neither git nor your tests (the mutation audit runs in disposable copies).",
  "faq.3.q": "Which agents does it work with?",
  "faq.3.a": "Claude Code and Hermes have a ready install. Kiro uses the same folder format. Any agent that reads markdown skills and runs commands should work.",
  "faq.4.q": "Does it replace Jira?",
  "faq.4.a": "It replaces the cards and documents flow: board, history, criteria and review live in files on GitHub. It does not replace notifications, structured assignees or SLAs, and sequential IDs can collide on parallel branches.",
  "faq.5.q": "Is the developer evaluation safe to use?",
  "faq.5.a": "It measures what GitHub shows and states what it cannot see: pair programming, mentoring, architecture and support. Use it for feedback and a development plan, with conversation and context, never as the only criterion for promotion, dismissal or pay.",
  "faq.6.q": "What is the license?",
  "faq.6.a": "MIT. The security skill was informed by Claude-BugHunter (MIT and CC BY 4.0) and the UI skill vendors UI/UX Pro Max (MIT); credits are in the NOTICE file.",
  "foot.lic": "MIT License",
  "foot.repo": "Repository",
  "foot.issues": "Report a problem",
  "foot.credits": "Credits",
  "foot.deck": "Presentation (slides)",
  "foot.privacy": "This page uses no cookies, trackers or third-party resources."
};

  const EN_META = {
    title: "Core Product Skills · RUP for your coding agent",
    description: "19 skills that bring the RUP to Claude Code, Kiro and Hermes: from idea to reviewed delivery, with tests that count and living documentation in the repository. Open source, no API key."
  };

  const root = document.documentElement;
  const nodes = Array.from(document.querySelectorAll("[data-k]"));
  const original = new Map(nodes.map(function (n) { return [n, n.innerHTML]; }));
  const meta = document.querySelector('meta[name="description"]');
  const originalMeta = { title: document.title, description: meta ? meta.getAttribute("content") : "" };
  const buttons = Array.from(document.querySelectorAll("[data-lang]"));

  function setLang(lang) {
    const en = lang === "en";
    nodes.forEach(function (n) {
      n.innerHTML = en ? EN[n.getAttribute("data-k")] : original.get(n);
    });
    root.lang = en ? "en" : "pt-BR";
    document.title = en ? EN_META.title : originalMeta.title;
    if (meta) meta.setAttribute("content", en ? EN_META.description : originalMeta.description);
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === lang)); });
    try { localStorage.setItem("lang", lang); } catch (e) { /* storage may be blocked: fine */ }
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () { setLang(b.getAttribute("data-lang")); });
  });

  let saved = null;
  try { saved = localStorage.getItem("lang"); } catch (e) { saved = null; }
  const wanted = saved || ((navigator.language || "pt").toLowerCase().indexOf("pt") === 0 ? "pt-BR" : "en");
  if (wanted === "en") setLang("en");

  const copy = document.getElementById("copiar");
  const cmd = document.getElementById("cmd");
  const said = document.getElementById("copiado");
  if (copy && cmd) {
    copy.addEventListener("click", function () {
      const text = cmd.innerText.trim();
      const done = function () {
        said.textContent = root.lang === "en" ? "Copied" : "Copiado";
        setTimeout(function () { said.textContent = ""; }, 2000);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        const range = document.createRange();
        range.selectNodeContents(cmd);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        done();
      }
    });
  }
})();
