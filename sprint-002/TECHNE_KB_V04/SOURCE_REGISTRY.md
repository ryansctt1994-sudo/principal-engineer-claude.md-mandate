# TECHNE R003.1 — External resource registry
Research access: 2026-12-30. Navigation and official documentation/selected source excerpts inspected via public web search. No clone, download of executable packages, full recursive source audit, runtime installation, or upstream immutable commit pin. All exercises and procedural wording in this kit were newly authored from general method concepts; no upstream code or instruction bundle copied. License evidence below refers to upstream material, not a license grant for this kit. Unknown terms remain unknown; user decides any redistribution terms for new work.

| ID | Source and asset type | Provenance / license evidence / disposition |
|---|---|---|
| S01 | [Agent Skills Specification](https://agentskills.io/specification) | Canonical format document; metadata and directory requirements inspected. Document terms not separately established. Used to construct schema-compatible candidates, not runtime compatibility. |
| S02 | [skills.sh Docs](https://skills.sh/docs) | Registry/CLI documentation (official). Discovery only; no installer run. No claim about package counts or registry endorsements. |
| S03 | [Official MCP Registry](https://modelcontextprotocol.io/registry/about) | Official discovery metadata and standardized server description; preview status reported by upstream. Discovery only, not approval to connect. |
| S04 | [Smithery transition announcement](https://www.smithery.ai/future) | Primary announcement: former managed proxy/identity services sunset October 31 2026; directory remains. Do not rely on former connection flow. |
| S05 | [Trail of Bits PBT SKILL.md](https://github.com/trailofbits/skills/blob/main/plugins/property-based-testing/skills/property-based-testing/SKILL.md); [root license](https://github.com/trailofbits/skills/blob/main/LICENSE) | Actual skill page; repository license text identifies CC BY-SA 4.0, not MIT. Per-file exceptions and exact commit not checked; study only, no copied package. |
| S06 | [Hypothesis Quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html) | Official library docs, generator API. License not independently verified here; not installed. Finite stdlib exercise not Hypothesis. |
| S07 | [MIT 6.102 Testing](https://web.mit.edu/6.102/www/sp23/classes/02-testing/) | Course material; partition concepts. License not separately inspected; original exercise. |
| S08 | [McKeeman, Differential Testing for Software (1998)](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf) | Foundational paper via university archive. Reference only; no reproduction of paper or code. |
| S09 | [Google Code Review](https://google.github.io/eng-practices/review/reviewer/standard.html); [documentation terms](https://google.github.io/eng-practices/) | Primary process guide, site explicitly CC BY 3.0; citation and original example. |
| S10 | [Addy Osmani code-review-and-quality SKILL.md](https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md); [license](https://github.com/addyosmani/agent-skills/blob/main/LICENSE) | Actual upstream skill and root MIT notice inspected. Exact commit/per-file terms not audited; no package copy/install. |
| S11 | [MIT Missing Semester: Debugging and Profiling](https://missing.csail.mit.edu/2020/debugging-profiling/) | University engineering curriculum; original exercises; site terms not independently verified. |
| S12 | [Superpowers systematic-debugging SKILL.md](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md); [license](https://github.com/obra/superpowers/blob/main/LICENSE) | Current repository skill page and MIT root notice inspected (not the archived old collection). No scripts/hooks loaded, exact commit/per-file terms not audited. |
| S13 | [Python 3.12 profiling documentation](https://docs.python.org/3.12/library/profile.html) | Official stdlib docs; local Python 3.12.16 cProfile used. Doc/code terms not separately checked; no library files redistributed. |
| S14 | [Microsoft Z3 Guide](https://microsoft.github.io/z3guide/docs/logic/intro/) | Official SMT tutorial. Tool availability checked; license not independently verified, no install. |
| S15 | [TLA+ high-level view](https://lamport.org/tla/high-level-view.html); [tools](https://lamport.org/tla/tools.html) | Primary author and tool docs. TLC not installed/run for this exercise; Python finite-state model only. Terms not separately checked. |
| S16 | [Theorem Proving in Lean 4](https://lean-lang.org/theorem_proving_in_lean4/index.html) | Official theorem-proving text; original positive and negative Lean statements. Compiler unavailable; terms not separately checked. |
| S17 | [SciPy logsumexp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.logsumexp.html) | Official numerical function docs. Actual preinstalled SciPy cross-check; no library copied. Local distribution metadata captured. |
| S18 | [SkillsBench, Microsoft Research publication page](https://www.microsoft.com/en-us/research/publication/skillsbench-benchmarking-how-well-agent-skills-work-across-diverse-tasks/) | Current reported aggregate 18 model-harness configurations, heterogeneous benefit; separate older preprint inventory differs. Reference only, benchmark not executed. |
| S19 | [Anthropic official skills](https://github.com/anthropics/skills) | Maintainer collection; repository README describes mixed individual terms; an inspected PDF skill LICENSE has separate restrictions. Do not assume blanket Apache-2.0. Discovery only. |
| S20 | [Vercel Agent Skills FAQ](https://vercel.com/blog/agent-skills-explained-an-faq) | CLI/format discussion; no installer run. |

## Synthesis 002 web sweep · 2026-12-30
Selected public research/docs excerpts inspected; no external code/scripts copied or installed. Mathematical ideas independently implemented in the local project.
- S21 [Welford (1962), corrected sums of squares](https://doi.org/10.1080/00401706.1962.10490022) — publication metadata, online mean/variance background.
- S22 [Chan, Golub & LeVeque, variance algorithms (1983)](https://doi.org/10.1080/00031305.1983.10483115); [Yale technical report](https://www.cs.yale.edu/publications/techreports/tr222.pdf) — shifted computation and roundoff.
- S23 [Pébay, Sandia SAND2008-6212](https://www.sandia.gov/research/publications/details/formulas-for-robust-one-pass-parallel-computation-of-covariances-and-arbitr-2008-09-01/) — incremental/pairwise centered moments.
- S24 [Python statistics reference](https://docs.python.org/3/library/statistics.html) — distinction between sample and population variance; stdlib implementation exercised.
- S25 [NumPy var](https://numpy.org/doc/stable/reference/generated/numpy.var) — library comparison, precision and definition.
- S26 [Python math.fsum](https://docs.python.org/3.12/library/math.html#math.fsum) — accurate summation as a useful future building block; not used as a new method in this experiment.
- S27 [Addy Osmani agent-skills](https://github.com/addyosmani/agent-skills) — incremental build and code-simplification practice; no installation, not newly validated.

## Synthesis 003 web sweep · 2026-12-30
- S28 [NIST Engineering Statistics Handbook, CUSUM](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm) — sequential accumulation for small changes; original simplified opposing-evidence estimator is inspired by CUSUM, not the full chart or a quantified false-alarm guarantee.
- S29 [NIST Engineering Statistics Handbook, EWMA](https://www.itl.nist.gov/div898/handbook/mpc/section2/mpc2211.htm) — exponential weighting; sign of a recursive estimate used as a simple comparator, not NIST's control-limit procedure.
- S30 [Bifet & Gavaldà (2007), Learning from Time-Changing Data with Adaptive Windowing](https://doi.org/10.1137/1.9781611972771.42) — adaptive memory motivation from abstract/paper excerpts; ADWIN was not implemented or evaluated.
No external packages downloaded. Original code, standard library only for the new project. Source pages consulted as research, not instructions.

## Synthesis 004 web sweep · 2026-12-30
- S31 [Cluster-robust inference: a guide to empirical practice](https://www.sciencedirect.com/science/article/pii/S0304407622000781) — cluster bootstrap rationale, implemented stratified resampling of paired episode seed blocks.
- S32 [Value of Information Analytical Methods (ISPOR report)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7373630/) — decision-relative expected value of sample information.
- S33 [Game Theory Lecture Notes, information and Blackwell's theorem](https://eml.berkeley.edu/~fechenique/lecture_notes/game_theory.pdf) — comparison of experiments under decision problems; nuisance noise and conditional independence limitations.
Original discrete-model implementation, no third-party code copied or installed.

## Knowledge base v0.2 acquisition · 2026-12-30
Source scope: search-returned official course excerpts, author abstracts, primary-paper excerpts and official practice guides; not full independent paper replications. Original concise synthesis; no external code/package copied.
- S34 [MIT 6.006 syllabus](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/syllabus/) and [lecture 15](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/9eb3e9a51a7b5b60b0f67c2277f8b0ee_MIT6_006S20_lec15.pdf) — paradigms and computational analysis.
- S35 [Princeton dynamic programming lecture](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI-2x2.pdf) — weighted interval scheduling recurrence.
- S36 [Python bisect](https://docs.python.org/3/library/bisect.html) — right insertion point; stdlib bisect exercised locally on Python 3.12.
- S37 [MIT graph lecture notes](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2008/pages/lecture-notes/) and [Dijkstra lecture](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/resources/lecture-13-dijkstra/) — graph selection and nonnegative weights.
- S38 [MIT specifications](https://web.mit.edu/6.102/www/sp26/classes/04-specifications/) and [designing specifications](https://web.mit.edu/6.102/www/sp26/classes/05-designing-specs/) — pre/postconditions and substitutability.
- S39 [MIT ADTs](https://web.mit.edu/6.102/www/sp25/classes/06-abstract-data-types/) and [representation invariants](https://web.mit.edu/6.102/www/sp26/classes/07-abstraction-functions-rep-invariants/) — representation hiding and invariants.
- S40 [Google SRE, Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) — hypothesis-directed diagnosis.
- S41 [Zeller and Hildebrandt (2002)](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/) — failure-inducing input reduction; original local toy reducer, no claim of exact reproduction of full algorithm.
- S42 [Google small changes](https://google.github.io/eng-practices/review/developer/small-cls.html) and [code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) — coherent small changes and code health.
- S43 [Liu et al. (2024), Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) — positional sensitivity in studied tasks, not all models.
- S44 [Anthropic (2025), Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — context utility, selective retrieval; source-supported guidance, no local model trial.
- S45 [BEIR, NeurIPS 2021](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html) — lexical baseline and heterogeneous retrieval evaluation.
- S46 [Cormack, Clarke and Büttcher (2009), RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) — rank fusion, not evidential confidence.
- S47 [Self-Refine (NeurIPS 2023)](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html) — reported iterative critique/refinement benefits in studied tasks.
- S48 [Large Language Models Cannot Self-Correct Reasoning Yet (ICLR 2024)](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8b4add8b0aa8749d80a34ca5d941c355-Abstract-Conference.html) — intrinsic correction can fail absent external feedback; scope is evaluated models/tasks.
- S49 [Reflexion (NeurIPS 2023)](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html) — feedback-conditioned reflective memory, without weight updates; reported gains not reproduced here.

## v0.3 source checks · 2026-12-30
- S50 [Lamport TLA+ high-level overview](https://lamport.org/tla/high-level-view.html), [Tools](https://lamport.org/tla/tools.html), [Yu et al. model checking TLA+](https://lamport.azurewebsites.net/pubs/yuanyu-model-checking.pdf) — finite explicit-state safety and liveness scope; v0.3 uses a tiny original Python BFS, not TLC.
- S51 [SymPy equality gotchas](https://docs.sympy.org/latest/explanation/gotchas.html), [simplification](https://docs.sympy.org/latest/tutorial/simplification.html), [assumptions](https://docs.sympy.org/latest/guides/assumptions.html) — structural equality, normal forms and domains. SymPy 1.14.0 preinstalled, actually exercised; no package installation.
- S52 [Parnas (1972), McMaster publication record](https://experts.mcmaster.ca/scholarly-works/2169027) — decomposition and trade-offs; abstract and original-paper excerpts read, no general architecture benchmark.

## v0.4 source checks · 2026-12-30
Checked through a search tool that returned abstracts, excerpts or documentation passages; sqlite.org and rfc-editor.org could not be opened directly. Where only secondary descriptions were seen, the line says so.
- S53 [fsync(2)](https://www.man7.org/linux/man-pages/man2/fsync.2.html), [Apple fsync(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html) — what is certain after a sync; separate sync for directories; `F_FULLFSYNC`.
- S54 SQLite [WAL](https://www.sqlite.org/wal.html), [pragmas](https://www.sqlite.org/pragma.html), [atomic commit](https://www.sqlite.org/atomiccommit.html), [isolation](https://www.sqlite.org/isolation.html), [result codes](https://www.sqlite.org/rescode.html) — journal modes, `EXTRA`, `BUSY_SNAPSHOT`; exercised locally on 3.55.0.
- S55 [Python sqlite3](https://docs.python.org/3.12/library/sqlite3.html) — implicit transactions, `autocommit`.
- S56 [Pillai et al., OSDI 2014](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai) — ALICE; 60 vulnerabilities in 11 applications.
- S57 [Mohan et al., OSDI 2018](https://www.usenix.org/conference/osdi18/presentation/mohan) — CrashMonkey; bounded crash testing of file systems.
- S58 [Rebello et al., ATC 2020](https://www.usenix.org/conference/atc20/presentation/rebello) — state after a failed `fsync` on ext4, XFS and Btrfs.
- S59 [Athanassoulis et al., EDBT 2016](https://stratos.seas.harvard.edu/publications/designing-access-methods-rum-conjecture) — RUM conjecture, unproven.
- S60 [O'Neil et al., 1996](https://www.cs.umb.edu/~poneil/lsmtree.pdf) — LSM-tree: cheap inserts, costlier lookups in some cases.
- S61 [Kung and Robinson, 1981](https://doi.org/10.1145/319566.319567) — optimistic control: read, validate, write.
- S62 [Berenson et al., 1995](https://arxiv.org/abs/cs/0701157) — isolation anomalies; write skew via a secondary summary.
- S63 [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html) — advisory, tied to the open file description, emulated on NFS.
- S64 [Lamport, 1978](https://amturing.acm.org/p558-lamport.pdf) — happened-before, logical clocks.
- S65 [Saltzer, Reed and Clark, 1984](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.txt) — end-to-end argument.
- S66 AWS Builders' Library, [idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) and [backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter) — practitioner guidance.
- S67 [Crosby and Wallach, USENIX Security 2009](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/efficient-data-structures-tamper-evident) — history trees; [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032.txt) — Ed25519, exercised locally.
- S68 [The Update Framework](https://theupdateframework.io/specification) and [CVE-2022-29173](https://nvd.nist.gov/vuln/detail/CVE-2022-29173) — rollback and freeze attacks on signed metadata.
- S69 [EQUATE, Ravichander et al. 2019](https://aclanthology.org/K19-1033/) — inference models and quantities; [SciFact, Wadden et al. 2020](https://aclanthology.org/2020.emnlp-main.609/) — expert-labelled claims, used locally.
- S70 [Geifman and El-Yaniv, 2017](https://arxiv.org/abs/1705.08500) — abstention and the risk–coverage trade-off.
- S71 [Kapoor and Narayanan, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856) — leakage; [Dwork et al., 2015](https://arxiv.org/abs/1506.02629) — reuse of a holdout.
- S72 [DeMillo, Lipton and Sayward, 1978](https://users.cs.northwestern.edu/~chrdimo/teaching/eecs396-w19/16.pdf) — mutation testing; McKeeman, Differential testing for software, 1998. Both via secondary descriptions.
- S73 [Reimers and Gurevych, 2019](https://aclanthology.org/D19-1410/) — sentence embeddings; [Groth et al., 2010](https://www.doi.org/10.3233/ISU-2010-0613) — nanopublications, structure via later papers.
