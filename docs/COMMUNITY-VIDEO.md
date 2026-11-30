English · [Türkçe](tr/COMMUNITY-VIDEO.md)

# How to present a stack (video and community guide)

Goal: draw the viewer into installing the stack and **building their own**.

## Video skeleton (3-5 min)

| Time | Section | Content |
|---|---|---|
| 0:00-0:15 | Hook | Show the result: the thing running (the bot answering, a chart streaming). "You set this up in 5 minutes." |
| 0:15-0:45 | What it is | What a stack is (one repo, one file), what this stack does. Diagram. |
| 0:45-2:15 | Install | console.komuta.io/stacks/new → Source → paste `komuta.yaml` → **Create plan** → the "Choose where this Stack goes" dialog (project, connections, repo) → review the plan → secrets (secure form) → Publish. Filling in the placeholders beforehand is not needed. Cut in real time, speed up the waiting moments. |
| 2:15-3:15 | Use | 2-3 real commands/tools. Show the confirm flow (two steps). |
| 3:15-4:15 | Make it yours | Add a 10-line tool under `plugins/`, push, redeploy, the new tool works. |
| 4:15-4:45 | Connect | Bridge: connect with n8n or a second stack (short). |
| 4:45-5:00 | Call to action | "Build your own stack" call + links. |

## Shot list

- [ ] Title plan: stack name + one-line promise
- [ ] Screenshot of the diagram (the mermaid in the README)
- [ ] The `komuta.yaml` in the repo (placeholders left as they are)
- [ ] Console: the `stacks/new` page, pasting, **Create plan**, the "Choose where this Stack goes" dialog, the plan review screen (spending limit and cost per resource visible)
- [ ] The secure secret form (**blur the values / use fake values**, never show a real token)
- [ ] Publish → run status (Queued → Preparing → Succeeded)
- [ ] The moment the product works (Telegram/UI)
- [ ] Adding to `plugins/`, push, redeploy
- [ ] A bridge example (n8n/second stack)
- [ ] Closing card: repo URL, "build your own stack" link

## Screen safety

- No real token, API key, chat id, email or account number **on screen**. Use a demo account, a test bot, fake values.
- Clear or hide the terminal history and `.env` before filming.
- Crop or blur the areas of the console that show account details.
- Film in demo mode (do not use a real account for products that move money).

## Description template

```
<STACK-NAME>: <one-line promise>

Install (5 min): <repo-url>
1. console.komuta.io/stacks/new > Source > paste komuta.yaml (or upload the file) > Create plan
2. Answer the "Choose where this Stack goes" dialog (project, connections, repo); no need to edit the YAML first
3. Review the plan > enter the secrets in the secure form > Publish

00:00 Hook
00:15 What a stack is
00:45 Install
02:15 Use
03:15 Make it yours (plugins/)
04:15 Connect (n8n / second stack)
04:45 Build your own stack

Build your own stack: <stack-spec repo URL>
Security note: secrets do not live in the repo, they are entered in the secure form.
```

## The "build your own stack" call

At the end of the video and in the description, say:

> "You can build a stack like this for your own project too: copy the `komuta-stack-spec` template, fill in `komuta.yaml`, check it with `validate_stack.py`, share the repo. Show us the stack you build."

Community suggestions: add `komuta-stack` to the repo topics; put the "Komuta Stack" badge in the README; put the video link at the top of the README.

## Honesty rules

- Every step you show must really have worked; do not cut past something that does not work, say "not yet".
- Say prices as "approximate/monthly"; show the plan screen.
- For products that move money or run transactions, put demo mode and the confirm flow up front.
