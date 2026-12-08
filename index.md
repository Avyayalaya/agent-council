---
title: Agent Council
layout: council
nav_order: 1
description: Keep your AI on track. Review supplied text against its purpose, constraints and evidence.
permalink: /
image: /docs/assets/council/social-preview.png
---
<!--
THESIS: Keep useful work while making unsupported claims visible; not a gallery of agent personalities.
OWN-WORLD: The supplied candidate's cool paper, ink, yellow change signal, Barlow hierarchy and flat rules.
STORY: Follow a fictional article through a genuine recorded Council run, then choose a real setup.
FIRST VIEWPORT: One large promise beside a brief, disputed passage and specific correction. The example is the primary action.
FORM: Adapt the existing prototype landing composition; no new concept selection. Working identity candidate, not approved branding.
-->
<section class="site-hero" aria-labelledby="site-title">
  <div class="site-copy">
    <h1 id="site-title"><span id="agent-council"></span>Keep your AI<br>on track.</h1>
    <p>Review AI-assisted text against its purpose and supplied evidence. See what needs to change, what to keep, and what remains uncertain.</p>
    <a class="primary-button" href="{{ '/walkthrough/' | relative_url }}">Follow an article through Council <svg class="icon" aria-hidden="true"><use href="#arrow"></use></svg></a>
    <a class="quiet-link" href="#install">Set up the current review engine</a>
    <p class="scope-note">Explore the review loop one step at a time: article, four reviewers, shared findings, decision and revision. A genuine recorded run on fictional material, not a live review service.</p>
  </div>
  <div class="hero-proof" aria-label="Real recorded review of a fictional article">
    <div class="proof-header"><svg class="icon" aria-hidden="true"><use href="#source"></use></svg><strong>A support pilot, written up.</strong><span>Recorded review</span></div>
    <div class="proof-brief"><span class="field-label">The article&rsquo;s claim</span><p>A faster support queue is a better customer experience.</p></div>
    <div class="proof-change"><span class="change-symbol" aria-hidden="true">!</span><p>&ldquo;Average handling time fell by 40 percent, without a drop in quality.&rdquo;</p><strong>The notes report a median. Quality is unresolved. Customer resolution time was not measured.</strong></div>
    <div class="proof-result"><svg class="icon" aria-hidden="true"><use href="#change"></use></svg><div><strong>REVISE &mdash; keep the useful argument.</strong><p>Watch Evidence&rsquo;s measurement check reach Skeptic, and Skeptic&rsquo;s customer-outcome question reach Evidence. Then inspect the actual synthesis and an author revision.</p></div></div>
    <a href="{{ '/walkthrough/' | relative_url }}" class="proof-footer">Read the article and the complete review trail <span aria-hidden="true">&rarr;</span></a>
  </div>
</section>

<section class="protocol-section" id="why-a-council-not-a-single-judge" aria-labelledby="current-title">
  <h2 id="current-title">A second look, with distinct responsibilities.</h2>
  <p class="section-lead" id="the-five-roles">The current engine reviews text you supply. Four roles start independently: Skeptic, Evidence, Voice and Strategy. They cross-read the available first-round findings once; a separate Adjudicator synthesizes the result.</p>
  <div class="workflow-strip" aria-label="Current default review protocol">
    <div><strong>Review independently</strong><span>Challenge the argument, support, voice and fit.</span></div>
    <svg class="icon" aria-hidden="true"><use href="#arrow"></use></svg>
    <div><strong>Cross-read once</strong><span>Record changed views and remaining disagreement.</span></div>
    <svg class="icon" aria-hidden="true"><use href="#arrow"></use></svg>
    <div><strong>Enforce a verdict</strong><span>Return reasons and required changes or explicit limitations.</span></div>
  </div>
  <div class="verdict-key" aria-label="Public verdicts">
    <span><svg class="icon" aria-hidden="true"><use href="#check"></use></svg><code>SHIP</code> Review cleared</span>
    <span><svg class="icon" aria-hidden="true"><use href="#change"></use></svg><code>REVISE</code> Changes needed</span>
    <span><svg class="icon" aria-hidden="true"><use href="#pause"></use></svg><code>HOLD</code> Blocking concern</span>
    <span><svg class="icon" aria-hidden="true"><use href="#incomplete"></use></svg><code>INCOMPLETE</code> Review incomplete</span>
  </div>
  <p class="small-text">The default quorum is three valid first-round reviews, not every reviewer completing both rounds. A failed second round can fall back to a valid first round. <a href="{{ '/docs/architecture.html' | relative_url }}">Read the protocol, failure handling and verdict policy.</a></p>
  <p class="small-text integration-note" id="modularity-invariant">Council is invoked outside the producing agent. Removing the gate need not change that agent&rsquo;s prompt. <a href="{{ '/docs/architecture.html' | relative_url }}#modularity-invariant">See the modularity contract.</a></p>
</section>

<section class="site-principle" id="status" aria-labelledby="limits-title">
  <h2 id="limits-title">A review is not proof or permission.</h2>
  <div>
    <p>Council assesses the support you provide; it does not browse to verify sources. Findings are model assessments. A <code>SHIP</code> verdict is not permission to publish, and comparative quality improvement over a single judge has not been demonstrated in published repository results.</p>
    <p>The opt-in <a href="{{ '/docs/task-workflow.html' | relative_url }}">task workflow</a> records requirements, captured versions and checks. A trusted Python host can authorise at most two producer repair/review cycles; Council never applies edits or publishes. SHIP cannot alone finish unmet or unassessed essential requirements. The <a href="{{ '/walkthrough/' | relative_url }}">article walkthrough</a> preserves one real review, including a synthesis retry; its later author revision has not been reviewed again.</p>
    <p><a href="{{ '/walkthrough/' | relative_url }}#voice">Your voice can become more specific over time</a> through writing samples and preferences you approve. Try the local-only approval illustration; it saves nothing. Council reads supplied files, not an automatically learned personality.</p>
    <p class="small-text">The <a href="{{ '/docs/assets/ai-review-loop-v1.0.png' | relative_url }}">author&rsquo;s existing review-workflow diagram</a> remains a personal workflow illustration, not an executable product state machine.</p>
  </div>
</section>

<section class="setup-section" id="install" aria-labelledby="install-title">
  <h2 id="install-title">Start with the current review engine.</h2>
  <p class="section-lead">Use the repository locally with Python 3.11&ndash;3.13 (the tested range) and a configured runtime. The offline mock needs no model; other adapters need their configured CLI or server and provider authentication. Local orchestration does not imply local inference.</p>
  <p id="see-it-work">New to Council? <a href="{{ '/walkthrough/' | relative_url }}">Start with the article review trail.</a> Open the draft, inspect the supplied pilot notes, then follow the four reviewers and adjudicator. You need no account or model to read it. The complete inputs and recorded outputs are in <code>examples/article-review/</code>; the <a href="{{ '/docs/demo.html' | relative_url }}">older recorded demo</a> remains separate historical material.</p>

  <details class="setup-route">
    <summary>Python (pip from source)</summary>
    <p>From a shell, clone the repository and create your configuration. The <code>cp</code> step below uses POSIX syntax; in PowerShell, use <code>Copy-Item council.yaml.example council.yaml</code>. Edit the configuration before running.</p>
    <pre><code>git clone https://github.com/Avyayalaya/agent-council.git
cd agent-council
pip install -e .
cp council.yaml.example council.yaml  # then edit
python -m agent_council review path/to/artifact.md --tier=1 --config=council.yaml</code></pre>
    <p>Replace <code>path/to/artifact.md</code> with your text file. The first observable result is a verdict and reasons in the terminal, with a review log and archived attempts at the configured paths. Setup errors and review failures must be read as errors, not approvals.</p>
    <a href="https://github.com/Avyayalaya/agent-council#readme">Full configuration and runtime instructions</a>
  </details>
  <details class="setup-route">
    <summary>Claude Code (plugin)</summary>
    <p>Requires Python on <code>PATH</code>, the MCP dependency in that interpreter, and an authenticated Claude CLI for the bundled <code>claude_cli</code> runtime.</p>
    <pre><code>python -m pip install "mcp&gt;=1.0"
claude plugin marketplace add Avyayalaya/agent-council
claude plugin install agent-council@agent-council</code></pre>
    <p>Restart Claude Code, then use <code>/agent-council:council-review path/to/artifact.md</code>. The bundled server imports its installed plugin source and starts with a labelled neutral review brief, not personal templates. Personal voice/goals context and more specific briefs are optional. See the <a href="https://github.com/Avyayalaya/agent-council#install">README installation guide</a> for storage, updates and source verification: installing from GitHub does not install an unpublished local candidate. The website itself runs no review.</p>
  </details>
  <details class="setup-route">
    <summary>MCP server (Claude Desktop, Cursor, Cline, custom agents)</summary>
    <p>After the Python setup, install the MCP dependency:</p>
    <pre><code>pip install "mcp&gt;=1.0"</code></pre>
    <p>Add to your client&rsquo;s MCP config, replacing both absolute paths:</p>
    <pre><code>{
  "mcpServers": {
    "agent-council": {
      "command": "python",
      "args": ["&lt;absolute-path&gt;/agent-council/mcp/agent_council_mcp_server.py"],
      "env": {
        "COUNCIL_CONFIG": "&lt;absolute-path&gt;/agent-council/council.yaml"
      }
    }
  }
}</code></pre>
    <p>The review tool is <code>council_review(artifact_path, tier=1)</code>. Opt-in <code>council_task_review</code> adds one captured task review and a readable report, with completion checks unassessed and no producer authority. Follow the <a href="{{ '/docs/mcp.html' | relative_url }}">MCP guide</a> for setup and private storage. Provider data handling and execution permissions remain your responsibility.</p>
  </details>
</section>
