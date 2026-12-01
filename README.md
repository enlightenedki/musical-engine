# «Сброс» — часть 1

Вертикальный 2D-ролик (1080×1920, 30 fps) про оператора 112 и молчащего ребёнка.
Вся анимация рисуется кодом (skia), звук собирается из озвучки и синтезированных эффектов.

## Сборка

```bash
uv venv .venv && . .venv/bin/activate
uv pip install skia-python numpy scipy faster-whisper   # + apt: ffmpeg libegl1 libgl1
for f in assets/voice/v*.mp3; do ffmpeg -y -i "$f" -ac 1 -ar 48000 "build/$(basename "${f%.mp3}").wav"; done
python tools/transcribe.py      # build/transcripts.json — тайминги слов для субтитров
python src/audio.py             # build/audio.wav — монтаж голоса, гудки, фон
python src/render.py            # out/sbros_part1.mp4
python src/render.py --sheet /tmp/sheet   # по одному кадру на каждый план
```

## Где что менять

| Файл | Что внутри |
| --- | --- |
| `src/script.py` | Монтажный лист: фрагменты озвучки, паузы, гудки, тексты субтитров (`*жёлтый*`, `{красный}`, `\|` — разбивка) |
| `src/timeline.py` | Абсолютные тайминги и привязка субтитров к словам |
| `src/audio.py` | Сведение голоса, гудки телефона, сирена, дыхание, фон |
| `src/chars.py` | Персонажи и реквизит |
| `src/scenes_a.py`, `src/scenes_b.py` | Планы (сцены 1–5 и 6–11), каждый привязан к слову в озвучке |
| `src/render.py` | Плашки, субтитры, зерно, кодирование |

Голос рассказчика — файлы `v01`–`v14`, реплики Марины — `v15`–`v17` (соответствие исходным именам в `assets/voice/index.tsv`).
