<div align="center">
  <img src="assets/banner.jpg" alt="Pyadhindi Lakshmi Narasimha Reddy — AI/ML & Full-Stack Engineer" width="100%" />
</div>

<h2 align="center">Pyadhindi Lakshmi Narasimha Reddy (Nani)</h2>

<p align="center">
  <strong>AI/ML &amp; Full-Stack Engineer building self-healing LLM agents, multi-agent RL systems, and production web platforms.</strong>
</p>

<p align="center">
  <a href="https://naniprabhas1302.github.io/"><img src="assets/badges/link-portfolio.svg" height="36" alt="Portfolio — naniprabhas1302.github.io" /></a>&nbsp;
  <a href="https://www.linkedin.com/in/lakshmi-narasimha-reddy-104972282/"><img src="assets/badges/link-linkedin.svg" height="36" alt="LinkedIn — Connect with Nani" /></a>&nbsp;
  <a href="https://orcid.org/0009-0001-6721-2855"><img src="assets/badges/link-orcid.svg" height="36" alt="ORCID — 0009-0001-6721-2855" /></a>&nbsp;
  <a href="mailto:naniprabhas1302@gmail.com"><img src="assets/badges/link-email.svg" height="36" alt="Email — naniprabhas1302@gmail.com" /></a>
</p>

---

<img src="assets/headers/research.svg" width="100%" alt="Research and publications section header" />

- **AIR 2026 · Springer LNNS** *(Accepted 15 Apr 2026 · Co-author · Nazarbayev University, Astana · DOI pending Springer publication)*  
  **"Multi-Agent Reinforcement Learning-Based Resilient Self-Healing Control for Dynamic Traffic Signal Networks"**  
  Decentralized PPO-based MARL with queue-based drift detection and self-healing recovery achieving a **4.25% SUMO queue reduction** across 3 independent runs on a 5-intersection network.  
  [Publication Page](https://naniprabhas1302.github.io/research/air-2026-marl-traffic-control/) · [ORCID](https://orcid.org/0009-0001-6721-2855)
- **SACSCJ 2026** *(Presented 2026 · Presenter)*  
  **"Explainable CNN-Based Automated Waste Classification Benchmarking on TrashNet"**  
  Controlled transfer-learning comparison (Baseline CNN, MobileNetV2, EfficientNet-B0) with class-weighted training and Grad-CAM visual attribution across **2,527 TrashNet images** (stratified 70:15:15 splits).  
  [Publication Page](https://naniprabhas1302.github.io/research/sacscj-2026-waste-classification/) · [ORCID](https://orcid.org/0009-0001-6721-2855)

---

<img src="assets/headers/projects.svg" width="100%" alt="Selected flagship engineering projects section header" />

<table>
  <tr>
    <th align="left">Flagship System &amp; Measured Outcomes</th>
    <th align="center">Architecture / Visual</th>
    <th align="left">Links</th>
  </tr>
  <tr>
    <td>
      <strong>TraceRecover</strong> — Evidence-grounded self-healing LLM agent reliability framework (<code>Plan → Execute → Recover → Verify → Decide</code>, 4-bit QLoRA <code>Qwen2.5-7B-Instruct</code> on <code>934</code> train / <code>235</code> val task-grouped examples, Gemini 503 failover).<br />
      <strong>Verified Results:</strong> <strong>100.0% / 89.0% / 79.0%</strong> task success at 0% / 20% / 40% injected faults (vs. 86% / 58% / 40% ReAct baseline), <strong>0.0% hallucination</strong>, paired McNemar <code>p = 1.03e-25</code> (<code>+84</code> net wins, <code>0</code> regressions, <code>n = 300</code>), <strong>217 passing CI tests</strong>.
    </td>
    <td align="center">
      <a href="https://github.com/NANIPRABHAS1302/TraceRecover">
        <img src="https://raw.githubusercontent.com/NANIPRABHAS1302/TraceRecover/main/docs/architecture.svg" width="300" alt="TraceRecover 5-layer self-healing system architecture diagram" />
      </a>
    </td>
    <td>
      <a href="https://github.com/NANIPRABHAS1302/TraceRecover">Repo</a><br />
      <a href="https://github.com/NANIPRABHAS1302/TraceRecover/releases/tag/v1.0.0">v1.0.0</a><br />
      <a href="https://naniprabhas1302.github.io/projects/tracerecover/">Case Study</a><br />
      <a href="https://naniprabhas1302.github.io/labs/tracerecover/">Trace Lab</a>
    </td>
  </tr>
  <tr>
    <td>
      <strong>UrbanShield-AI</strong> — All-India environmental safety risk index &amp; probabilistic safe-routing platform on <strong>Uber H3 Res-8</strong>, <strong>NetworkX</strong> weighted Dijkstra, FastAPI, and Leaflet.js.<br />
      <strong>Verified Results:</strong> <strong>1,397 real open-data H3 cells</strong> across 4 Indian cities (Bengaluru 543, Hyderabad 435, Kochi 291, Anantapur 128), <strong>33 FastAPI endpoints</strong>, 5-profile P50/P90 probabilistic fleet routing, Guardian Circle opt-in TTL, and <strong>37/37 passing CI pytest tests</strong>.
    </td>
    <td align="center">
      <a href="https://github.com/NANIPRABHAS1302/UrbanShield-AI">
        <img src="https://raw.githubusercontent.com/NANIPRABHAS1302/UrbanShield-AI/main/assets/svg/system-architecture.svg" width="300" alt="UrbanShield-AI multi-layer H3 spatial routing architecture diagram" />
      </a>
    </td>
    <td>
      <a href="https://github.com/NANIPRABHAS1302/UrbanShield-AI">Repo</a><br />
      <a href="https://github.com/NANIPRABHAS1302/UrbanShield-AI/releases/tag/v1.0.0">v1.0.0</a><br />
      <a href="https://naniprabhas1302.github.io/projects/urbanshield-ai/">Case Study</a>
    </td>
  </tr>
  <tr>
    <td>
      <strong>agentheal</strong> — Framework-agnostic, 100% offline self-healing reliability layer (<code>@heal</code>) for tool-calling LLM agents with 6 deterministic detectors, 5 recovery policies, OTLP/JSON tracing, and a FastAPI + React/Vite dashboard.<br />
      <strong>Verified Results:</strong> <strong>90.91%</strong> task success (<code>120/132</code>) vs. <strong>9.09%</strong> baseline (<code>+81.82 pp</code>) and <strong>90.00%</strong> fault recovery (<code>108/120</code>) on AgentHeal-Bench v1 at <code>0.335 ms</code> mean latency, <strong>49 passing pytest tests</strong> with <strong>95.4% coverage</strong> (<code>ruff</code> + strict <code>mypy</code>).
    </td>
    <td align="center">
      <a href="https://github.com/NANIPRABHAS1302/agentheal">
        <img src="https://raw.githubusercontent.com/NANIPRABHAS1302/agentheal/main/docs/media/dashboard-preview.png" width="300" alt="AgentHeal dark-mode trace timeline and failure heatmap dashboard preview" />
      </a>
    </td>
    <td>
      <a href="https://github.com/NANIPRABHAS1302/agentheal">Repo</a><br />
      <a href="https://github.com/NANIPRABHAS1302/agentheal/releases/tag/v1.0.0">v1.0.0</a><br />
      <a href="https://naniprabhas1302.github.io/projects/agentheal/">Case Study</a>
    </td>
  </tr>
</table>

---

<img src="assets/headers/metrics.svg" width="100%" alt="Live GitHub metrics section header" />

<p align="center">
  <img src="github-metrics.svg" width="100%" alt="NANIPRABHAS1302 live GitHub metrics dashboard with single 3D isometric contribution calendar, commit streaks, top languages, and repository activity summary" />
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://naniprabhas1302.vercel.app/api/where-i-am?theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://naniprabhas1302.vercel.app/api/where-i-am?theme=light" />
    <img src="https://naniprabhas1302.vercel.app/api/where-i-am?theme=dark" width="100%" alt="World map highlighting India with Bengaluru marker, live IST time, live Open-Meteo weather, and GitHub stats" />
  </picture>
</p>

---

<img src="assets/headers/stack.svg" width="100%" alt="Grouped technical stack section header" />

<table>
  <tr>
    <td align="left"><strong>ML / RL &amp; Agents</strong></td>
    <td align="left">
      <img src="https://img.shields.io/badge/PyTorch-0D1117?style=flat-square&amp;logo=pytorch&amp;logoColor=E11D48" alt="PyTorch" />
      <img src="https://img.shields.io/badge/LightGBM-0D1117?style=flat-square&amp;logo=python&amp;logoColor=E11D48" alt="LightGBM" />
      <img src="https://img.shields.io/badge/Scikit--Learn-0D1117?style=flat-square&amp;logo=scikitlearn&amp;logoColor=E11D48" alt="Scikit-Learn" />
      <img src="https://img.shields.io/badge/MARL_/_PPO-0D1117?style=flat-square&amp;logo=openai&amp;logoColor=E11D48" alt="MARL and PPO" />
      <img src="https://img.shields.io/badge/QLoRA_/_NLI-0D1117?style=flat-square&amp;logo=huggingface&amp;logoColor=E11D48" alt="QLoRA and NLI" />
      <img src="https://img.shields.io/badge/LangGraph_/_MCP-0D1117?style=flat-square&amp;logo=langchain&amp;logoColor=E11D48" alt="LangGraph and MCP" />
      <img src="https://img.shields.io/badge/ChromaDB-0D1117?style=flat-square&amp;logo=databricks&amp;logoColor=E11D48" alt="ChromaDB" />
      <img src="https://img.shields.io/badge/SHAP_/_Grad--CAM-0D1117?style=flat-square&amp;logo=opencv&amp;logoColor=E11D48" alt="SHAP and Grad-CAM" />
    </td>
  </tr>
  <tr>
    <td align="left"><strong>Backend &amp; Data</strong></td>
    <td align="left">
      <img src="https://img.shields.io/badge/Python_3.12-0D1117?style=flat-square&amp;logo=python&amp;logoColor=E11D48" alt="Python 3.12" />
      <img src="https://img.shields.io/badge/FastAPI-0D1117?style=flat-square&amp;logo=fastapi&amp;logoColor=E11D48" alt="FastAPI" />
      <img src="https://img.shields.io/badge/Node.js_/_Express-0D1117?style=flat-square&amp;logo=nodedotjs&amp;logoColor=E11D48" alt="Node.js and Express" />
      <img src="https://img.shields.io/badge/SQLite_/_MongoDB-0D1117?style=flat-square&amp;logo=sqlite&amp;logoColor=E11D48" alt="SQLite and MongoDB" />
      <img src="https://img.shields.io/badge/Uber_H3_/_NetworkX-0D1117?style=flat-square&amp;logo=openstreetmap&amp;logoColor=E11D48" alt="Uber H3 and NetworkX" />
      <img src="https://img.shields.io/badge/Pandas_/_SciPy-0D1117?style=flat-square&amp;logo=pandas&amp;logoColor=E11D48" alt="Pandas and SciPy" />
      <img src="https://img.shields.io/badge/OpenTelemetry-0D1117?style=flat-square&amp;logo=opentelemetry&amp;logoColor=E11D48" alt="OpenTelemetry" />
    </td>
  </tr>
  <tr>
    <td align="left"><strong>Frontend</strong></td>
    <td align="left">
      <img src="https://img.shields.io/badge/Next.js_15-0D1117?style=flat-square&amp;logo=nextdotjs&amp;logoColor=E11D48" alt="Next.js 15" />
      <img src="https://img.shields.io/badge/React_/_Vite-0D1117?style=flat-square&amp;logo=react&amp;logoColor=E11D48" alt="React and Vite" />
      <img src="https://img.shields.io/badge/TypeScript-0D1117?style=flat-square&amp;logo=typescript&amp;logoColor=E11D48" alt="TypeScript" />
      <img src="https://img.shields.io/badge/Tailwind_CSS-0D1117?style=flat-square&amp;logo=tailwindcss&amp;logoColor=E11D48" alt="Tailwind CSS" />
      <img src="https://img.shields.io/badge/Leaflet.js-0D1117?style=flat-square&amp;logo=leaflet&amp;logoColor=E11D48" alt="Leaflet.js" />
      <img src="https://img.shields.io/badge/Streamlit_/_Plotly-0D1117?style=flat-square&amp;logo=streamlit&amp;logoColor=E11D48" alt="Streamlit and Plotly" />
    </td>
  </tr>
  <tr>
    <td align="left"><strong>DevOps &amp; Testing</strong></td>
    <td align="left">
      <img src="https://img.shields.io/badge/Docker-0D1117?style=flat-square&amp;logo=docker&amp;logoColor=E11D48" alt="Docker" />
      <img src="https://img.shields.io/badge/GitHub_Actions-0D1117?style=flat-square&amp;logo=githubactions&amp;logoColor=E11D48" alt="GitHub Actions" />
      <img src="https://img.shields.io/badge/Pytest_/_Playwright-0D1117?style=flat-square&amp;logo=pytest&amp;logoColor=E11D48" alt="Pytest and Playwright" />
      <img src="https://img.shields.io/badge/Ruff_/_Mypy-0D1117?style=flat-square&amp;logo=ruff&amp;logoColor=E11D48" alt="Ruff and Mypy" />
      <img src="https://img.shields.io/badge/Vercel_/_Cloud_Run-0D1117?style=flat-square&amp;logo=vercel&amp;logoColor=E11D48" alt="Vercel and Cloud Run" />
      <img src="https://img.shields.io/badge/Lighthouse_/_Axe_WCAG-0D1117?style=flat-square&amp;logo=lighthouse&amp;logoColor=E11D48" alt="Lighthouse and Axe WCAG" />
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td style="border-left: 4px solid #E11D48; padding-left: 12px;">
      <strong>VERIFIED GITHUB ACHIEVEMENTS &amp; RESEARCH CREDENTIALS</strong><br />
      <sub>LIVE MILESTONE SYNC VIA GITHUB ACTIONS</sub>
    </td>
  </tr>
</table>

<p align="left">
  <a href="https://github.com/NANIPRABHAS1302?tab=achievements">
    <img src="./assets/achievements/pull-shark.png" width="64" alt="Pull Shark GitHub achievement" />
  </a>
  <a href="https://github.com/NANIPRABHAS1302?tab=achievements">
    <img src="./assets/achievements/yolo.png" width="64" alt="YOLO GitHub achievement" />
  </a>
  <a href="https://github.com/NANIPRABHAS1302?tab=achievements">
    <img src="./assets/achievements/quickdraw.png" width="64" alt="Quickdraw GitHub achievement" />
  </a>
</p>

<p align="left">
  <img src="https://img.shields.io/badge/PULL_SHARK-X2_BUILDER-E11D48?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Pull Shark Badge" />
  <img src="https://img.shields.io/badge/YOLO-SHIPPED_DIRECT-0D1117?style=for-the-badge&amp;logo=git&amp;logoColor=E11D48" alt="YOLO Badge" />
  <img src="https://img.shields.io/badge/QUICKDRAW-FAST_TRIAGE-E11D48?style=for-the-badge&amp;logo=githubactions&amp;logoColor=white" alt="Quickdraw Badge" />
  <img src="https://img.shields.io/badge/SPRINGER_LNNS-AIR_2026_CO--AUTHOR-0D1117?style=for-the-badge&amp;logo=springer&amp;logoColor=E11D48" alt="Springer AIR 2026 Co-Author" />
  <img src="https://img.shields.io/badge/SACSCJ_2026-CONFERENCE_PRESENTER-E11D48?style=for-the-badge&amp;logo=academia&amp;logoColor=white" alt="SACSCJ 2026 Presenter" />
</p>

<!-- TARGET-MILESTONES:START -->
<p align="left">
  <sub><strong>TARGET MILESTONES</strong> · LIVE UNLOCK PROGRESS (REMAINING OBTAINABLE GITHUB ACHIEVEMENTS)</sub><br />
  <img src="https://img.shields.io/badge/Pair_Extraordinaire-1%2F1_Pending_Sync-991b1b?style=flat-square&labelColor=18181b&logo=git&logoColor=dc2626" alt="Target Milestone: Pair Extraordinaire (1/1 Co-Authored PR Pending GitHub Sync)" />
  <img src="https://img.shields.io/badge/Galaxy_Brain-0%2F2_Answers-7f1d1d?style=flat-square&labelColor=18181b&logo=github&logoColor=dc2626" alt="Target Milestone: Galaxy Brain (0/2 Accepted Discussion Answers)" />
  <img src="https://img.shields.io/badge/Starstruck-1%2F16_Repo_Stars-991b1b?style=flat-square&labelColor=18181b&logo=github&logoColor=dc2626" alt="Target Milestone: Starstruck (1/16 Stars on Top Repository)" />
  <img src="https://img.shields.io/badge/Public_Sponsor-0%2F1_Sponsor-7f1d1d?style=flat-square&labelColor=18181b&logo=githubsponsors&logoColor=dc2626" alt="Target Milestone: Public Sponsor (0/1 Active Sponsorship)" />
</p>
<!-- TARGET-MILESTONES:END -->

---

<details>
<summary><strong>More Flagship Systems, Applied AI &amp; MLOps Suite (v1.0.0), Experience &amp; Certifications</strong></summary>

<br />

### Additional Public Production Repositories (`v1.0.0`)

| System | Domain &amp; Architecture | Stack | Verified Evaluation &amp; Tests |
| :--- | :--- | :--- | :--- |
| **[superr-selector-s2](https://github.com/NANIPRABHAS1302/superr-selector-s2)** | Bayesian hierarchical cricket reliability &amp; IPL 2027 auction valuation engine + 7-page Streamlit War Room ([Case Study](https://naniprabhas1302.github.io/projects/superr-selector-s2/)) | `Python 3.12` `SciPy` `Scikit-Learn` `Streamlit` | **193,988** deliveries (`819` matches, `824` batters / `596` bowlers); **115** pytest audits (`54` clean-clone CI) |
| **[voting-checker](https://github.com/NANIPRABHAS1302/voting-checker)** | Multilingual Indian voter eligibility checker, Web Speech API, Leaflet map &amp; resilient ECI assistant ([Live App](https://voting-checker.vercel.app)) | `Node.js` `Express` `Leaflet` `Vercel` | **6** Indian languages (`en/te/kn/ta/ml/hi`), zero-downtime ECI fallback; **6/6** `node:test` passing |
| **[rag-vs-ml-bench](https://github.com/NANIPRABHAS1302/rag-vs-ml-bench)** | Side-by-side evaluation harness comparing classical LightGBM routing against ChromaDB vector RAG synthesis | `Python` `LightGBM` `ChromaDB` `Next.js 15` | **96.7%** LightGBM vs. **90.0%** RAG (`360` docs / `60` queries); **2.1x** faster p50, **431x** lower cost/1k; **24** tests |
| **[mcp-dev-orchestrator](https://github.com/NANIPRABHAS1302/mcp-dev-orchestrator)** | Permission-gated MCP v2 server &amp; local agent control plane (`ALLOW` / `REQUIRE_APPROVAL` / `DENY`) with SQLite audit logs | `Python` `MCP SDK v2` `FastAPI` `SQLite` | Path-traversal &amp; read-only SQL guards; **46** unit &amp; integration tests |
| **[hybrid-browser-agent](https://github.com/NANIPRABHAS1302/hybrid-browser-agent)** | DOM accessibility-tree (`aria_snapshot`) browser agent with Vision fallback &amp; human-in-the-loop pause/resume gates | `Python` `Playwright` `FastAPI` `SQLite` | Deterministic ARIA ref routing + canvas vision fallback; **40** tests |
| **[streamguard-mlops](https://github.com/NANIPRABHAS1302/streamguard-mlops)** | Real-time fraud scoring &amp; data-drift monitoring pipeline with cost-sensitive threshold optimization over WebSockets | `Python` `LightGBM` `FastAPI` `WebSockets` | **0.181 ms** inference, **+25 pp** recall lift (`-10.2%` expected loss), live PSI/KS |
| **[live-multimodal-coach](https://github.com/NANIPRABHAS1302/live-multimodal-coach)** | Bidirectional WebSocket voice, code, and whiteboard coaching studio with real-time rubric scoring | `Next.js 15` `TypeScript` `FastAPI WS` `SQLite` | Sub-250ms local multimodal feedback loop (`p50`/`p95` tracked); **26** tests |

### Experience &amp; Internships

- **Full Stack Development Intern — InternsElite** *(Remote · May 2026 – Jul 2026)* — MERN full-stack apps, REST APIs, database workflows, and Git collaboration.
- **Software Development Intern — Cognifyz IT Solutions** *(Remote · Apr 2026 – May 2026)* — Shipped four responsive browser applications (*Cyber Quiz Challenge*, *Pattern Generator Pro*, *TaskFlow Pro*, *TempSync Pro*) in a 30-day cycle.
- **Web Development Intern — CodSoft** *(Remote · Mar 2026 – Apr 2026)* — Interactive HTML5/CSS3/ES6 JavaScript applications with modular DOM state management.
- **Full Stack Development Intern — EduPhoenix Solutions** *(Remote · Apr 2025 – Jun 2025)* — Integrated ML and computer vision backends into full-stack web workflows.

### Hackathons &amp; Verified Certifications

- **Runner-Up (Team Hackwhiz)** — Innovex Storm Hackathon 2026, SRMIST Chennai via Unstop *(Apr 2026)* · **Rank #46** — IPL Crunch '26 Data &amp; ML Challenge *(Jun 2026 · 289,673+ deliveries)*
- **Certifications:** AWS Academy Cloud Foundations · Google Cloud Skills Boost · Red Hat Academy (Linux) · Cisco Networking Academy (CCNA, SRWE, Cybersecurity, Data Science) · MongoDB University · IBM SkillsBuild · Deloitte Australia Data Analytics Simulation (Forage) · IISc Bengaluru GenAI &amp; ML Workshop

</details>

---

<p align="center">
  <a href="https://naniprabhas1302.github.io/"><strong>Portfolio</strong></a> ·
  <a href="https://naniprabhas1302.github.io/resume/"><strong>1-Page ATS Resume</strong></a> ·
  <a href="https://www.linkedin.com/in/lakshmi-narasimha-reddy-104972282/"><strong>LinkedIn</strong></a> ·
  <a href="https://orcid.org/0009-0001-6721-2855"><strong>ORCID</strong></a> ·
  <a href="mailto:naniprabhas1302@gmail.com"><strong>naniprabhas1302@gmail.com</strong></a>
</p>
