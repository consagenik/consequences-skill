# consequences-skill

[Українська](#українська) · [English](#english)

## Українська

Навик для Claude, який перевіряє рішення так само, як сторінка «Наслідки рішень»: що буде через 1, 10 і 50 років і як рішення узгоджується з 17 тезами книги «Архітектор реальності». Його зроблено для тарифу Free, де сама сторінка не може звертатися до Claude.

<img src="screens/hero-uk-desktop.png" width="560" alt="Перший екран сторінки на комп'ютері"> <img src="screens/hero-uk-phone.png" width="180" alt="Перший екран сторінки на телефоні">

Навик працює в звичайному чаті Claude. Три перевірки (Математик, Еколог, Соціолог), потім Критик, потім підсумок за 17 тезами. У чаті ви отримуєте короткий звіт і файл з одним рядком тексту. Скопіюйте рядок із файлу й вставте його на сторінці через «Вставити звіт», і там відкриється повний звіт з усіма вкладками. Рішення збережеться в «Мої рішення» у вашому браузері.

<img src="screens/report-uk-desktop.png" width="740" alt="Приклад звіту: вердикт і 17 тез">

Сторінка: https://claude.ai/artifact/9uu7XLJaGqmGnNphbW3bJ4

### Як встановити

1. Завантажте архів: https://github.com/consagenik/consequences-skill/releases/latest/download/consequences-skill.zip
2. У Claude відкрийте налаштування й увімкніть виконання коду та створення файлів.
3. У розділі навичок додайте завантажений архів, не розпаковуючи його.
4. У новому чаті напишіть, наприклад: «Перевір рішення: поставити тепловий насос замість газового котла в приватному будинку».

### Що й куди надсилається

Звіт залишається в чаті. Навик нікуди нічого не надсилає. Якщо ви самі попросите поділитися рішенням, навик дасть посилання на Google Form з уже заповненим звітом і ключем. Якщо звіт задовгий для посилання, навик дасть файл, звідки його треба скопіювати у форму. Форма надсилається, лише коли ви поставите там галочку згоди й натиснете «Надіслати». Ні імені, ні пошти навик не питає й не збирає.

### Для розробників

Тексти перевірок і межі навик бере зі сторінки: `node build.mjs path/to/artifact/index.html` заново створює `consequences-skill/references/` і архів `dist/consequences-skill.zip`. Якщо на сторінці не знайдеться потрібний фрагмент, збірка зупиниться з помилкою. Тести: `python3 test_payload.py`.

## English

A Claude skill that checks a decision the same way as the page «Наслідки рішень» (Decision consequences): what happens in 1, 10 and 50 years, and how the decision fits the 17 theses of the book «Архітектор реальності». It is meant for the Free plan, where the page itself cannot call Claude.

<img src="screens/hero-en-desktop.png" width="560" alt="The page's first screen on a desktop"> <img src="screens/hero-en-phone.png" width="180" alt="The page's first screen on a phone">

The skill runs in an ordinary Claude chat: three reviewers (math, ecology, people), then a critic, then a summary against the 17 theses. In the chat you get a short report and a file with one line of text. Copy the line from the file, paste it into the page with «Вставити звіт» (Paste a report), and the full report opens there with all its tabs. The decision is kept in «Мої рішення» (My decisions) in your browser.

<img src="screens/report-en-desktop.png" width="740" alt="An example report: the verdict and the 17 theses">

The page: https://claude.ai/artifact/9uu7XLJaGqmGnNphbW3bJ4

### Install

1. Download the archive: https://github.com/consagenik/consequences-skill/releases/latest/download/consequences-skill.zip
2. In Claude's settings, turn on code execution and file creation.
3. In the skills section, add the downloaded archive as it is, without unpacking it.
4. In a new chat, write for example: "Check my decision: a heat pump instead of a gas boiler in a family house".

### What is sent where

The report stays in the chat, and the skill sends nothing anywhere. If you ask to share a decision, the skill gives you a link to a Google Form with the report and its key filled in. When the report is too long for a link, you get a file to copy it from into the form instead. The form is sent only when you tick the consent box there and press Submit. The skill never asks for your name or email and collects neither.

### For developers

The skill takes the check's prompts and limits from the page: `node build.mjs path/to/artifact/index.html` rebuilds `consequences-skill/references/` and the archive `dist/consequences-skill.zip`, and stops with an error if a piece of the page is not found. Tests: `python3 test_payload.py`.
