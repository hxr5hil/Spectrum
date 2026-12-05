# Spectrum

Spectrum is a media-monitoring dashboard that turns a collection of news articles into a source-linked briefing. It includes a Next.js demo that runs on bundled data and a Flask service that runs a scikit-learn topic classifier.

[Open the hosted demo](https://spectrum-eight-theta.vercel.app)

## Try the briefing workflow

1. Open the feed and filter by topic, sentiment, or keyword.
2. Check **Include in brief** on stories worth sharing. Your selection stays available as you change filters and pages.
3. Review the selected headlines, remove any you no longer need, and click **Export Brief**. The text file includes excerpts, feed dates, publishers, and original article URLs.

The feed shows where its data came from and when it loaded. **Pull Live RSS News** requests fresh coverage on demand. Brief selections are held for the current browser page session.

## Run locally

Use Node.js 22 and Python 3.12. The demo only needs Node.js.

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000. To enable the Flask backend, open a second terminal at the repo root and run:

```sh
python -m pip install -r backend/requirements.txt
python backend/server.py
```

Set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` in `frontend/.env.local` and restart Next.js. The Vercel demo uses `frontend` as its root directory and leaves this variable unset.

| Capability | Next.js demo | Flask mode |
| --- | --- | --- |
| Initial feed | Bundled JSON archive | Bundled CSV corpus |
| Topic inference | Keyword rules | TF-IDF and logistic regression |
| Live RSS | On-demand updates in the browser | On-demand updates to the server's in-memory feed |
| Sentiment | Heuristic scoring for new text | Heuristic scoring for new text |

The alert and rebuttal features are prototypes. Flask records alert dispatches in memory, and the standalone demo has no dispatch endpoint. Neither mode sends email. Video Studio uses sample transcripts and simulated results, and rebuttals are template drafts for human review.

## Topic classifier benchmark

From the repo root after installing the Python requirements:

```sh
python backend/train_classifier.py
```

The script uses a fixed seed and an approximately 80/20 stratified group split of `models/Datasets/labelled.csv`. It groups by normalized headline so matching headlines stay together. The TF-IDF vocabulary is fitted on training rows only. The report compares the classifier with a majority-class baseline and shows precision, recall, and F1 by topic.

| Model | Held-out accuracy | Held-out macro-F1 |
| --- | ---: | ---: |
| Majority class | 14.48% | 0.025 |
| TF-IDF + logistic regression | 80.38% | 0.807 |

Measured on 2,314 held-out articles out of 11,583 labeled rows across 10 topics. Judiciary and Culture were the lowest-performing topics by F1. The benchmark evaluates topic classification on one split of the repository dataset. Similar stories with different headlines may still cross the split, and performance on recent RSS articles remains unmeasured.

The benchmark leaves the checked-in model file alone. To train an artifact on the full dataset after evaluation, pass `--output PATH`. Flask loads `backend/ministry_model.joblib`.

## Verification

GitHub Actions runs TypeScript checks, a production build, and the classifier benchmark. To run the frontend checks locally:

```sh
cd frontend
npm run typecheck
npm run build
```

MIT licensed. See [LICENSE](LICENSE).
