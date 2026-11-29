# Refine a new-hire equipment app in four prompts

[Vibe Coding](https://noca.ai/vibe-coding/) is how you build a production app in Noca by describing it, then describing the changes. This demo is four follow-up prompts that turn a request list into a governed equipment-approval app.

## What the demo does

Prompt 1 creates a public review desk with three fictional equipment requests. Prompt 2 adds a rule that requests over 500 need a second approver. Prompt 3 adds the approver name and a download of the approval record. Prompt 4 adds an audit list on the same page.

There is no public Noca URL yet. Add it to `demo_url` when the published view link loads without a sign-in. The companies and requests in the prompts are fictional.

## Flow

```mermaid
flowchart LR
  p1[Prompt 1: request list] --> p2[Prompt 2: amount rule]
  p2 --> p3[Prompt 3: download record]
  p3 --> p4[Prompt 4: audit list]
  p4 --> app[Published Noca app]
```

## Quick start

1. Read the four prompts below.
2. In Noca Apps, paste prompt 1, then paste prompts 2, 3, and 4 as follow-ups on the same app.
3. Publish the app and open a request, check the amount rule, decide, and download the record.
4. Create a free Noca account if you need one: [sign up](https://app.noca.ai/signup?utm_source=github&utm_medium=referral&utm_campaign=vibe-coding-demo).

## The exact prompt

```text
1. Create a public new-hire equipment request app. Prefill three fictional requests. A reviewer can open a request and approve it or send it back. No login and no CRM.
2. Add a rule: requests over 500 need a second approver before they can be approved.
3. After a decision, show who approved it and add a Download button for the approval record.
4. Add an audit list on the same page with the request, the amount, the decision, and the approver.
```

## How it works

Each prompt is sent to the same Noca app. Noca changes that app instead of generating a new one. The first prompt is the screen. The later prompts are the governance: a threshold, a named approver, a downloaded record, and an audit list.

This repository stores those prompts and the product links. It does not imitate the app with a local script. When you publish the view URL, that link becomes the live demo.

## FAQ

### Where is the live demo?

A public view URL is added here after the app is published in Noca. Until then, the four prompts in demo/prompt.md are the demo.

### What is a prompt iteration?

Each follow-up prompt changes the same Noca app instead of starting over. This demo uses four prompts, from a request list to a second-approver rule, a download, and an audit list.

### What should the finished app do?

A reviewer opens a fictional equipment request, sees whether a second approver is required, approves it or sends it back, and downloads the approval record.

### Can I build this from Claude or ChatGPT?

Yes, through the Noca MCP Server, using the Builder tools. Paste the prompts in order. Do not commit a workspace MCP URL.

### Why is there no code that calls Noca?

The published app is the demo. A local script would not show vibe coding, so this repo keeps the prompt iterations and the live URL once it exists.

### How is this different from the app builder demo?

The app builder demo is one prompt and one published app. This demo is the follow-up prompts that add the amount rule, the download, and the audit list to the same app.

## Related Noca products

- [Vibe Coding](https://noca.ai/vibe-coding/)
- [Noca Apps (Prompt to App)](https://noca.ai/prompt-to-app/)
- [Approval Workflow](https://noca.ai/approval-workflow/)
- [Internal Tool and Portal Builder](https://noca.ai/internal-tool-builder/)
- Solution: [Employee onboarding automation](https://noca.ai/solutions/employee-onboarding/)
- Customer story: [Avney Rosha](https://noca.ai/customers/avney-rosha/)
- Comparison: [Noca vs Retool](https://noca.ai/compare/noca-vs-retool/)

## About Noca

Noca is an AI business automation platform that combines apps, forms, document generation, e-signatures, workflows, AI agents and 60+ enterprise integrations (Salesforce, NetSuite, SAP, Priority, HubSpot, monday.com and more). Teams build with natural-language prompts and run their processes from ChatGPT, Claude and Grok through the Noca MCP Server.
