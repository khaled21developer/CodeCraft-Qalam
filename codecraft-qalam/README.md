# CodeCraft Qalam (قلم)

> Write, summarize and transcribe — with AI.

![CodeCraft Qalam (قلم)](docs/cover.png)

An Arabic AI content platform for content creators, companies and agencies. Draft articles, summarize long texts, transcribe audio and get image and keyword suggestions — so your team spends its time on editing, not blank pages.

**[Live demo](DEMO_LINK)**

## Preview

![CodeCraft Qalam (قلم) demo](docs/demo.gif)

## Features

- AI article writing
- Text summarization
- Audio-to-text transcription
- Image and keyword suggestions
- Arabic-first interface
- Can be white-labelled for agencies

## Tech stack

Python · Django · AI API · PostgreSQL · Docker

## Getting started

### With Docker

```bash
git clone https://github.com/khaled21developer/CodeCraft-Qalam.git
cd CodeCraft-Qalam
cp .env.example .env   # then fill in your values
docker compose up --build
```

### Without Docker

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000

> Add your AI provider key to `.env` (`AI_API_KEY=...`). Never commit the `.env` file.

## License

Source-available for personal and educational use.
Commercial use, resale or white-label deployment requires a license from CodeCraft — [get in touch](https://wa.me/972592416760).

## Contact

Built by **Khaled Hammad** — founder of **CodeCraft** (Gaza, Palestine).

- WhatsApp: [+972 59 241 6760](https://wa.me/972592416760)
- Email: khalidrhamad@gmail.com
- GitHub: [@khaled21developer](https://github.com/khaled21developer)
