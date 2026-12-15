# consequences-skill

English · [Українська](README.uk.md)

A Claude skill that checks a decision the same way as the Decision consequences page: what happens in 1, 10 and 50 years, and how the decision fits the 17 theses of the book [Architect of Reality](https://anthosphere.com). It is meant for the Free plan, where the page itself cannot call Claude.

<img src="screens/hero-en-desktop.png" width="560" alt="The page's first screen on a desktop"> <img src="screens/hero-en-phone.png" width="180" alt="The page's first screen on a phone">

The skill runs in an ordinary Claude chat: three reviewers (math, ecology, people), then a critic, then a summary against the 17 theses. In the chat you get a short report and a file with one line of text. Copy the line from the file, paste it into the page with "Paste a report", and the full report opens there with all its tabs. The decision is kept in "My decisions" in your browser. When the page's chat needs fresh data from the web, press "Copy conversation" there and paste it into a chat with the skill: it runs the searches first and continues the conversation, and a re-check updates the same decision on the page.

<img src="screens/report-en-desktop.png" width="740" alt="An example report: the verdict and the 17 theses">

The page: https://claude.ai/artifact/9uu7XLJaGqmGnNphbW3bJ4

## Install

1. Download the archive: https://github.com/consagenik/consequences-skill/releases/latest/download/consequences-skill.zip
2. In Claude's settings, turn on code execution and file creation.
3. In the skills section, add the downloaded archive as it is, without unpacking it.
4. In a new chat, write for example: "Check my decision: a heat pump instead of a gas boiler in a family house".

## What is sent where

The report stays in the chat, and the skill sends nothing anywhere. If you ask to share a decision, the skill gives you a link to a Google Form with the report and its key filled in. When the report is too long for a link, you get a file to copy it from into the form instead. The form is sent only when you tick the consent box there and press Submit. The skill never asks for your name or email and collects neither.

## For developers

The skill takes the check's prompts and limits from the page: `node build.mjs path/to/artifact/index.html` rebuilds `consequences-skill/references/` and the archive `dist/consequences-skill.zip`, and stops with an error if a piece of the page is not found. Tests: `python3 test_payload.py`.
