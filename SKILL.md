---
name: skill-creator
description: Use when asked to create a new skill or update an existing skill that extends agent capabilities with specialized knowledge, workflows, or tool integrations.
effort-level: medium
user-invocable: true
---

# Skill Creator

This skill provides guidance for creating effective skills.

## About Skills

Skills are modular, self-contained folders that extend Codex's capabilities by providing
specialized knowledge, workflows, and tools. Think of them as "onboarding guides" for specific
domains or tasks—they transform Codex from a general-purpose agent into a specialized agent
equipped with procedural knowledge that no model can fully possess.

### What Skills Provide

1. Specialized workflows - Multi-step procedures for specific domains
2. Tool integrations - Instructions for working with specific file formats or APIs
3. Domain expertise - Company-specific knowledge, schemas, business logic
4. Bundled resources - Scripts, references, and assets for complex and repetitive tasks

## Core Principles

### Concise is Key

The context window is a public good. Skills share the context window with everything else Codex needs: system prompt, conversation history, other Skills' metadata, and the actual user request.

**Default assumption: Codex is already very smart.** Only add context Codex doesn't already have. Challenge each piece of information: "Does Codex really need this explanation?" and "Does this paragraph justify its token cost?"

Prefer concise examples over verbose explanations.

**Token efficiency targets:**
- Skills that load every session or every message: **body < 200 words**
- Other skills: **body < 500 words**
- If over budget, move content to `references/` files — they load on demand, not upfront

### Set Appropriate Degrees of Freedom

Match the level of specificity to the task's fragility and variability:

**High freedom (text-based instructions)**: Use when multiple approaches are valid, decisions depend on context, or heuristics guide the approach.

**Medium freedom (pseudocode or scripts with parameters)**: Use when a preferred pattern exists, some variation is acceptable, or configuration affects behavior.

**Low freedom (specific scripts, few parameters)**: Use when operations are fragile and error-prone, consistency is critical, or a specific sequence must be followed.

Think of Codex as exploring a path: a narrow bridge with cliffs needs specific guardrails (low freedom), while an open field allows many routes (high freedom).

### Skill Types

Choose the type before writing — it shapes every other design decision:

| Type | Invocation | Design Priority | Example |
|------|-----------|-----------------|---------|
| **Reactive** (default) | User explicitly asks | Clear description triggers | `pdf-editor`, `todo` |
| **Proactive** | Phrase patterns in conversation | Tight trigger patterns, low effort-level | `commitment-detector` |
| **Compliance/Behavioral** | Every response in context | Rationalization tables + mandatory testing | `slack-reply` |
| **Reference** | User looks something up | Scannability, strong headers, quick to scan | `api-guide` |
| **Workflow** | User starts a multi-step process | Progressive disclosure, clear step sequence | `sow-creator` |

Each type has distinct failure modes: Compliance skills get bypassed if not tested. Workflow skills bloat if not progressively disclosed. Reactive skills don't fire if the description is too vague.

### Anatomy of a Skill

Every skill consists of a required SKILL.md file and optional bundled resources:

```
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter metadata (required)
│   │   ├── name: (required)
│   │   ├── description: (required)
│   │   └── invocation, effort-level, triggers, etc. (optional)
│   └── Markdown instructions (required)
├── agents/ (recommended)
│   └── openai.yaml - UI metadata for skill lists and chips
└── Bundled Resources (optional)
    ├── scripts/          - Executable code (Python/Bash/etc.)
    ├── references/       - Documentation intended to be loaded into context as needed
    └── assets/           - Files used in output (templates, icons, fonts, etc.)
```

#### SKILL.md (required)

Every SKILL.md consists of:

- **Frontmatter** (YAML): Contains `name` and `description` (both required) plus optional behavior fields (`invocation`, `effort-level`, `triggers`, etc.). `name` and `description` are the primary triggering mechanism — be clear and comprehensive about what the skill does and when to use it. See the Frontmatter section in Step 4 for the full field reference.
- **Body** (Markdown): Instructions and guidance for using the skill. Only loaded AFTER the skill triggers (if at all).

#### Agents metadata (recommended)

- UI-facing metadata for skill lists and chips
- Read references/openai_yaml.md before generating values and follow its descriptions and constraints
- Create: human-facing `display_name`, `short_description`, and `default_prompt` by reading the skill
- Generate deterministically by passing the values as `--interface key=value` to `scripts/generate_openai_yaml.py` or `scripts/init_skill.py`
- On updates: validate `agents/openai.yaml` still matches SKILL.md; regenerate if stale
- Only include other optional interface fields (icons, brand color) if explicitly provided
- See references/openai_yaml.md for field definitions and examples

#### Bundled Resources (optional)

##### Scripts (`scripts/`)

Executable code (Python/Bash/etc.) for tasks that require deterministic reliability or are repeatedly rewritten.

- **When to include**: When the same code is being rewritten repeatedly or deterministic reliability is needed
- **Example**: `scripts/rotate_pdf.py` for PDF rotation tasks
- **Benefits**: Token efficient, deterministic, may be executed without loading into context
- **Note**: Scripts may still need to be read by Codex for patching or environment-specific adjustments

##### References (`references/`)

Documentation and reference material intended to be loaded as needed into context to inform Codex's process and thinking.

- **When to include**: For documentation that Codex should reference while working
- **Examples**: `references/finance.md` for financial schemas, `references/mnda.md` for company NDA template, `references/policies.md` for company policies, `references/api_docs.md` for API specifications
- **Use cases**: Database schemas, API documentation, domain knowledge, company policies, detailed workflow guides
- **Benefits**: Keeps SKILL.md lean, loaded only when Codex determines it's needed
- **Best practice**: If files are large (>10k words), include grep search patterns in SKILL.md
- **Avoid duplication**: Information should live in either SKILL.md or references files, not both. Prefer references files for detailed information unless it's truly core to the skill—this keeps SKILL.md lean while making information discoverable without hogging the context window. Keep only essential procedural instructions and workflow guidance in SKILL.md; move detailed reference material, schemas, and examples to references files.
- **Don't re-document external APIs or CLIs**: If a skill uses a tool with its own docs or `--help`, point to the references/ file — don't enumerate flags or API fields inline. "See `scripts/ingest.py --help` for full options" beats a 30-line flag table in SKILL.md.

##### Assets (`assets/`)

Files not intended to be loaded into context, but rather used within the output Codex produces.

- **When to include**: When the skill needs files that will be used in the final output
- **Examples**: `assets/logo.png` for brand assets, `assets/slides.pptx` for PowerPoint templates, `assets/frontend-template/` for HTML/React boilerplate, `assets/font.ttf` for typography
- **Use cases**: Templates, images, icons, boilerplate code, fonts, sample documents that get copied or modified
- **Benefits**: Separates output resources from documentation, enables Codex to use files without loading them into context

#### What to Not Include in a Skill

A skill should only contain essential files that directly support its functionality. Do NOT create extraneous documentation or auxiliary files, including:

- README.md
- INSTALLATION_GUIDE.md
- QUICK_REFERENCE.md
- CHANGELOG.md
- etc.

The skill should only contain the information needed for an AI agent to do the job at hand. It should not contain auxiliary context about the process that went into creating it, setup and testing procedures, user-facing documentation, etc. Creating additional documentation files just adds clutter and confusion.

#### Cross-Skill References

Don't duplicate content from other skills — reference them instead:

- ✅ `REQUIRED: Read the slack-reply skill before responding in Slack.`
- ❌ Copy-pasting Slack reply rules into every skill that touches Slack

**Never use `@file` force-loading for cross-skill refs.** It burns the full context of that skill immediately, defeating progressive disclosure. A plain-text reference (`See the foo-bar skill`) lets Codex decide when it actually needs to load it.

### Progressive Disclosure Design Principle

Skills use a three-level loading system to manage context efficiently:

1. **Metadata (name + description)** - Always in context (~100 words)
2. **SKILL.md body** - When skill triggers (<5k words)
3. **Bundled resources** - As needed by Codex (Unlimited because scripts can be executed without reading into context window)

#### Progressive Disclosure Patterns

Keep SKILL.md body to the essentials and under 500 lines to minimize context bloat. Split content into separate files when approaching this limit. When splitting out content into other files, it is very important to reference them from SKILL.md and describe clearly when to read them, to ensure the reader of the skill knows they exist and when to use them.

**Key principle:** When a skill supports multiple variations, frameworks, or options, keep only the core workflow and selection guidance in SKILL.md. Move variant-specific details (patterns, examples, configuration) into separate reference files.

**Pattern 1: High-level guide with references**

```markdown
# PDF Processing

## Quick start

Extract text with pdfplumber:
[code example]

## Advanced features

- **Form filling**: See [FORMS.md](FORMS.md) for complete guide
- **API reference**: See [REFERENCE.md](REFERENCE.md) for all methods
- **Examples**: See [EXAMPLES.md](EXAMPLES.md) for common patterns
```

Codex loads FORMS.md, REFERENCE.md, or EXAMPLES.md only when needed.

**Pattern 2: Domain-specific organization**

For Skills with multiple domains, organize content by domain to avoid loading irrelevant context:

```
bigquery-skill/
├── SKILL.md (overview and navigation)
└── reference/
    ├── finance.md (revenue, billing metrics)
    ├── sales.md (opportunities, pipeline)
    ├── product.md (API usage, features)
    └── marketing.md (campaigns, attribution)
```

When a user asks about sales metrics, Codex only reads sales.md.

Similarly, for skills supporting multiple frameworks or variants, organize by variant:

```
cloud-deploy/
├── SKILL.md (workflow + provider selection)
└── references/
    ├── aws.md (AWS deployment patterns)
    ├── gcp.md (GCP deployment patterns)
    └── azure.md (Azure deployment patterns)
```

When the user chooses AWS, Codex only reads aws.md.

**Pattern 3: Conditional details**

Show basic content, link to advanced content:

```markdown
# DOCX Processing

## Creating documents

Use docx-js for new documents. See [DOCX-JS.md](DOCX-JS.md).

## Editing documents

For simple edits, modify the XML directly.

**For tracked changes**: See [REDLINING.md](REDLINING.md)
**For OOXML details**: See [OOXML.md](OOXML.md)
```

Codex reads REDLINING.md or OOXML.md only when the user needs those features.

**Important guidelines:**

- **Avoid deeply nested references** - Keep references one level deep from SKILL.md. All reference files should link directly from SKILL.md.
- **Structure longer reference files** - For files longer than 100 lines, include a table of contents at the top so Codex can see the full scope when previewing.

## Skill Creation Process

Skill creation involves these steps:

1. Understand the skill with concrete examples
2. Plan reusable skill contents (scripts, references, assets)
3. Initialize the skill (run init_skill.py)
4. Edit the skill (implement resources and write SKILL.md)
5. Validate the skill (run quick_validate.py)
6. Test without the skill (Iron Law — observe failure modes before finalizing)
7. Iterate based on real usage

Follow these steps in order, skipping only if there is a clear reason why they are not applicable.

### Skill Naming

- Use lowercase letters, digits, and hyphens only; normalize user-provided titles to hyphen-case (e.g., "Plan Mode" -> `plan-mode`).
- When generating names, generate a name under 64 characters (letters, digits, hyphens).
- Prefer short, verb-led phrases that describe the action.
- Namespace by tool when it improves clarity or triggering (e.g., `gh-address-comments`, `linear-address-issue`).
- Name the skill folder exactly after the skill name.

### Step 1: Understanding the Skill with Concrete Examples

Skip this step only when the skill's usage patterns are already clearly understood. It remains valuable even when working with an existing skill.

To create an effective skill, clearly understand concrete examples of how the skill will be used. This understanding can come from either direct user examples or generated examples that are validated with user feedback.

For example, when building an image-editor skill, relevant questions include:

- "What functionality should the image-editor skill support? Editing, rotating, anything else?"
- "Can you give some examples of how this skill would be used?"
- "I can imagine users asking for things like 'Remove the red-eye from this image' or 'Rotate this image'. Are there other ways you imagine this skill being used?"
- "What would a user say that should trigger this skill?"

To avoid overwhelming users, avoid asking too many questions in a single message. Start with the most important questions and follow up as needed for better effectiveness.

Conclude this step when there is a clear sense of the functionality the skill should support.

### Step 2: Planning the Reusable Skill Contents

To turn concrete examples into an effective skill, analyze each example by:

1. Considering how to execute on the example from scratch
2. Identifying what scripts, references, and assets would be helpful when executing these workflows repeatedly

Example: When building a `pdf-editor` skill to handle queries like "Help me rotate this PDF," the analysis shows:

1. Rotating a PDF requires re-writing the same code each time
2. A `scripts/rotate_pdf.py` script would be helpful to store in the skill

Example: When designing a `frontend-webapp-builder` skill for queries like "Build me a todo app" or "Build me a dashboard to track my steps," the analysis shows:

1. Writing a frontend webapp requires the same boilerplate HTML/React each time
2. An `assets/hello-world/` template containing the boilerplate HTML/React project files would be helpful to store in the skill

Example: When building a `big-query` skill to handle queries like "How many users have logged in today?" the analysis shows:

1. Querying BigQuery requires re-discovering the table schemas and relationships each time
2. A `references/schema.md` file documenting the table schemas would be helpful to store in the skill

To establish the skill's contents, analyze each concrete example to create a list of the reusable resources to include: scripts, references, and assets.

### Step 3: Initializing the Skill

At this point, it is time to actually create the skill.

Skip this step only if the skill being developed already exists. In this case, continue to the next step.

When creating a new skill from scratch, always run the `init_skill.py` script. The script conveniently generates a new template skill directory that automatically includes everything a skill requires, making the skill creation process much more efficient and reliable.

Usage:

```bash
scripts/init_skill.py <skill-name> --path <output-directory> [--resources scripts,references,assets] [--examples]
```

Examples:

```bash
scripts/init_skill.py my-skill --path skills/public
scripts/init_skill.py my-skill --path skills/public --resources scripts,references
scripts/init_skill.py my-skill --path skills/public --resources scripts --examples
```

The script:

- Creates the skill directory at the specified path
- Generates a SKILL.md template with proper frontmatter and TODO placeholders
- Creates `agents/openai.yaml` using agent-generated `display_name`, `short_description`, and `default_prompt` passed via `--interface key=value`
- Optionally creates resource directories based on `--resources`
- Optionally adds example files when `--examples` is set

After initialization, customize the SKILL.md and add resources as needed. If you used `--examples`, replace or delete placeholder files.

Generate `display_name`, `short_description`, and `default_prompt` by reading the skill, then pass them as `--interface key=value` to `init_skill.py` or regenerate with:

```bash
scripts/generate_openai_yaml.py <path/to/skill-folder> --interface key=value
```

Only include other optional interface fields when the user explicitly provides them. For full field descriptions and examples, see references/openai_yaml.md.

### Step 4: Edit the Skill

When editing the (newly-generated or existing) skill, remember that the skill is being created for another instance of Codex to use. Include information that would be beneficial and non-obvious to Codex. Consider what procedural knowledge, domain-specific details, or reusable assets would help another Codex instance execute these tasks more effectively.

#### Learn Proven Design Patterns

Consult these helpful guides based on your skill's needs:

- **Multi-step processes**: See references/workflows.md for sequential workflows and conditional logic
- **Specific output formats or quality standards**: See references/output-patterns.md for template and example patterns

These files contain established best practices for effective skill design.

#### Start with Reusable Skill Contents

To begin implementation, start with the reusable resources identified above: `scripts/`, `references/`, and `assets/` files. Note that this step may require user input. For example, when implementing a `brand-guidelines` skill, the user may need to provide brand assets or templates to store in `assets/`, or documentation to store in `references/`.

Added scripts must be tested by actually running them to ensure there are no bugs and that the output matches what is expected. If there are many similar scripts, only a representative sample needs to be tested to ensure confidence that they all work while balancing time to completion.

If you used `--examples`, delete any placeholder files that are not needed for the skill. Only create resource directories that are actually required.

#### Update SKILL.md

**Writing Guidelines:** Always use imperative/infinitive form.

##### Frontmatter

Write the YAML frontmatter with `name` and `description` (required) plus optional behavior fields:

**Required:**

- `name`: The skill name
- `description`: Primary triggering mechanism. Include what the skill does and specific triggers/contexts for when to use it. Include all "when to use" info here — the body is only loaded after triggering.
  - Example: `"Comprehensive document creation, editing, and analysis... Use when Codex needs to work with .docx files for: (1) Creating new documents, (2) Modifying content..."`

> ⚠️ **CRITICAL TRAP: Description ≠ Workflow Summary**
>
> If the description summarizes the *workflow*, Claude will follow it and skip reading the body entirely — treating the description as sufficient instructions. **This was discovered empirically and is a real failure mode.**
>
> **The description must ONLY describe *when* to trigger — never *what to do step-by-step*.**
>
> | ❌ BAD — skips body | ✅ GOOD — loads body |
> |---------------------|----------------------|
> | `"Use when creating SOWs — gather notes, draft sections, review with user"` | `"Use when consultant asks to create a proposal, SOW, or statement of work"` |
> | `"Use for Slack replies — check channel, format message, avoid message tool"` | `"MANDATORY rules for Slack communication. Read this before every Slack response."` |
>
> The body exists to hold the workflow. The description holds only the trigger.

**Optional — Invocation & Behavior:**

- `invocation: proactive | reactive` — How the skill activates.
  - `reactive` (default): Loaded when user asks for something matching the description.
  - `proactive`: Self-activates when trigger patterns appear in conversation. Use for background behaviors that shouldn't require the user to ask.

- `effort-level: low | medium | high | max` — Cognitive budget hint.
  - `low`: Quick heuristic check (format rules, simple detection)
  - `medium`: Moderate analysis (task management, summarization)
  - `high`: Thorough multi-step reasoning (proposal critique, research)
  - `max`: Exhaustive analysis — use sparingly (legal review, full audits)

- `user-invocable: true | false` (default `true`) — Whether the skill appears in command/slash lists. Set `false` for background behaviors the user shouldn't need to invoke manually (e.g., commitment detector, pattern recognizer).

- `triggers:` — **Proactive skills only.** Specific phrases that activate the skill. Be precise: too broad fires constantly, too narrow never fires.

  ```yaml
  triggers:
    - "I'll send you"
    - "I promised to"
    - "I committed to"
  ```

**Optional — Tool Scoping:**

- `allowed-tools:` — Restricts which tools the skill can access. Use for skills that run scripts or perform narrow operations and shouldn't reach for unrelated tools (e.g., web search, Slack, email).

  ```yaml
  allowed-tools:
    - bash
    - read_file
    - write_file
  ```

  Omit this field to allow all available tools (the default). Only add it when a skill should be sandboxed to a specific set of tools for safety or focus.

**Optional — I/O Schema:**

For complex skills, declare what they consume and produce:

```yaml
inputs:
  - name: conversation_text
    type: string
    description: The conversation content
outputs:
  - name: stored_memory
    type: memory_ops
    description: Memory operation result
```

#### Proactive vs Reactive Skills

| | Proactive | Reactive |
|---|---|---|
| Trigger | Phrase patterns in conversation | User explicitly asks |
| Examples | Commitment detector, format enforcer | Todo manager, PDF editor |
| `user-invocable` | Usually `false` | Usually `true` |
| `effort-level` | Prefer `low`–`medium` (fires often) | Any |

**Good trigger patterns** (specific, unambiguous):
- `"I'll send you"` ✅
- `"I committed to"` ✅
- `"before end of month"` ✅ (deadline context)

**Bad trigger patterns** (too broad):
- `"I"` ❌ — fires on every message
- `"send"` ❌ — too ambiguous
- `"help"` ❌ — matches everything

#### Example Proactive Skill Designs

**Commitment Detector** — tracks promises without being asked:
```yaml
invocation: proactive
effort-level: high
user-invocable: false
triggers:
  - "I'll send you"
  - "I promised to"
  - "I committed to"
  - "I told them I would"
```

**Deadline Spotter** — surfaces approaching deadlines when mentioned:
```yaml
invocation: proactive
effort-level: low
user-invocable: false
triggers:
  - "by tomorrow"
  - "due Friday"
  - "deadline is"
  - "before end of month"
```

**Format Enforcer** — silently applies platform rules on every reply:
```yaml
invocation: proactive
effort-level: low
user-invocable: false
# No triggers needed — active on every message in the channel context
```

##### Body

Write instructions for using the skill and its bundled resources.

**Rationalization Tables (required for Compliance/Behavioral skills)**

When a skill enforces behavior Claude might be tempted to skip, document the specific rationalizations it will generate — then counter them directly. Without this, Claude pattern-matches on surface context ("I'm in Slack, I should use Slack tools") and ignores the rule.

Example for a Slack reply rule:

| Claude will rationalize... | Counter it with... |
|---------------------------|-------------------|
| "I'll use the message tool to make sure it delivers correctly" | "Your text output IS the reply. The gateway handles delivery automatically." |
| "The user asked me to send a message, so I should use the message tool" | "Only use the tool for: file uploads, emoji reactions, or explicit cross-posts." |

Keep the table tight — 2–4 rows covering the most likely escapes. If you don't know what Claude will rationalize yet, run Step 6 (Test Without the Skill) first — then come back and fill in the table.

**Cross-skill integration notes**

If the skill's body needs to reference other skills, use a plain-text reference — not `@file` force-loading:

- ✅ `"REQUIRED: Read the slack-reply skill before responding in Slack."`
- ❌ `@file /skills/slack-reply/SKILL.md` — loads immediately, burns context

### Step 5: Validate (and optionally Package) the Skill

Once development of the skill is complete, validate the skill folder to catch basic issues early:

```bash
scripts/quick_validate.py <path/to/skill-folder>
```

The validation script checks YAML frontmatter format, required fields, and naming rules. If validation fails, fix the reported issues and run the command again.

To package a validated skill into a portable `.skill` file (a zip archive):

```bash
scripts/quick_validate.py <path/to/skill-folder> --package
scripts/quick_validate.py <path/to/skill-folder> --package -o dist/
```

The `.skill` file contains the full skill directory and can be shared, versioned, or installed elsewhere. Packaging automatically excludes `__pycache__`, `.DS_Store`, `.git`, and other artifacts.

### Step 6: Test Without the Skill First (Iron Law)

Before finalizing any new skill, run the task *cold* — ask Codex to do the job without the skill loaded — and observe exactly where things go wrong.

Note the specific failure modes:
- Does it use the wrong tool?
- Does it hallucinate a workflow or steps?
- Does it miss a non-obvious constraint?
- Does it produce incorrect output format?

**Write the skill to fix those exact failures.** Don't add content for hypothetical problems; fix observed ones. This produces lean, targeted skills instead of defensive over-documentation.

For **Compliance/Behavioral skills** this step is mandatory — you need to see the rationalizations Claude generates before you can write the counters. Run the task without the skill, capture the wrong behavior, then write the rationalization table to address it directly.

### Step 7: Iterate

After testing the skill in real use, users may request improvements. Often this happens right after using the skill, with fresh context of how the skill performed.

**Iteration workflow:**

1. Use the skill on real tasks
2. Notice struggles or inefficiencies
3. Identify how SKILL.md or bundled resources should be updated
4. Implement changes and test again
