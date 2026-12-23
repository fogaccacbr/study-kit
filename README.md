# Study Kit

Study Kit is a free, open-source app for studying any subject with quizzes, flashcards, practical drills, timed exams, and boss fights with Brix. The library starts empty so you can use your own material.

## Get started

[Open Study Kit in your browser](https://eduardofogaca.com/study-kit/) to start studying.

To use the app offline, choose a download from the [latest release](https://github.com/fogaccacbr/study-kit/releases/latest):

- [Standalone HTML](https://github.com/fogaccacbr/study-kit/releases/latest/download/study-kit.html) — open the downloaded file in your browser. It includes the app, fonts, and sound effects. No installation or account is required.
- [ZIP package](https://github.com/fogaccacbr/study-kit/releases/latest/download/study-kit.zip) — extract the archive and open `index.html`. The package also includes the README, MIT license, and optional Python launcher.

- In **My Library**, create categories, questions, decks, and flashcards. Questions can have one or more correct answers.
- In **My Library → Settings**, set your daily goal, quiz length, exam length and time limit, accuracy target, and question categories for each boss.
- In **My Library → Challenges**, edit matching, ordered rules, interpretation, and classification drills. Each editor shows the expected fields. For ordered rules, the first rule whose conditions match a case determines the action.

## Import, export, and backups

In **My Library → Import & backup**, paste content or choose a file. Review the preview before applying changes.

- **Questions** support plain-text blocks, JSON rows, and JSON objects. For JSON objects, use `question`, `options`, `answer`, `explanation`, and `category`. Use letters or zero-based indexes for answers. Use a list for multiple correct answers.
- **Flashcards** support JSON objects with `front`, `back`, and `deck`. For tab-separated files, use one card per line with front, back, and an optional deck name in separate columns. Select **Flashcards (tab-separated)** before importing.
- **Download study content** exports categories, questions, decks, flashcards, and drills. **Download full backup** also includes settings and progress. Use a full backup to restore your study data or move to another browser.
- The importer accepts legacy schema 2 `study.json` files. It preserves custom questions, their review history, daily activity, and exam history. Items that existed only in the old bundled bank cannot be recovered from a backup.

When you open the HTML directly, your progress is saved in browser storage. Export a backup before moving the file or switching browsers.

## Optional file-based autosave

Keep [`launch.py`](launch.py) and `index.html` in the same folder. Run `python launch.py` with Python 3.8 or later. The launcher opens the app at `http://127.0.0.1:8770` and shows the path to `study.json` on the overview page. When you restore a backup, the launcher keeps the previous state in `study.previous.json`.

## License

The app is available under the [MIT License](LICENSE). The embedded Barlow Condensed, IBM Plex Sans, and IBM Plex Mono fonts include their SIL Open Font License notices in the HTML.
