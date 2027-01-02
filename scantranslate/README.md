<div align="center">

<img src="screenshots/icon.png" width="110" alt="ScanTranslate icon">

# ScanTranslate

### Paper → Text → Translation → Searchable PDF

**One photo in. Living text out — in about 10 seconds.**

Free Android app by **Hasib Developer** · No account · No watermark · No subscription

[![Download APK](https://img.shields.io/badge/⬇_Download-ScanTranslate.apk_(6.3_MB)-14532d?style=for-the-badge)](https://github.com/hasibdev786/hasib-developer-tools/raw/main/scantranslate/ScanTranslate.apk)
[![Android](https://img.shields.io/badge/Android-7.0%2B-3ddc84?style=for-the-badge&logo=android&logoColor=white)](#install)
[![Watch](https://img.shields.io/badge/▶_Watch_the_build-YouTube-ff0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/ZPJGf68b4dM)

<img src="screenshots/01-cover.png" width="820" alt="ScanTranslate — paper to text, 94% in 10 seconds">

</div>

---

## 📸 Screenshots

| Read text — 94% confidence | Searchable PDF | Result |
|:---:|:---:|:---:|
| <img src="screenshots/02-read-text-94.png" width="280"> | <img src="screenshots/03-searchable-pdf.png" width="280"> | <img src="screenshots/04-result.png" width="280"> |
| 87 words read in 2.3 seconds from a crooked photo | Ctrl+F works inside your scan — forever | Searchable, copyable, translated |

| English sample document | Persian sample document |
|:---:|:---:|
| <img src="screenshots/05-sample-english.jpg" width="330"> | <img src="screenshots/06-sample-persian.jpg" width="330"> |
| Rental agreement — OCR **94.0%** | School notice — OCR **86.0%** |

---

## ✨ Features

- 📷 **Scan any paper** — camera or gallery, multiple pages, remove bad shots
- 🔧 **Fix bad photos** — rotate + contrast enhance before reading
- 🔤 **OCR in English + فارسی (Persian)** — or both together
- 📴 **Works fully offline** — OCR engine and both language packs are **inside the APK**, no first-run download, no internet needed to read text
- 🌐 **Translate English ⇄ فارسی** — strong online translation when you have internet, built-in offline dictionary (216 common words) when you don't, with a clear badge showing which mode was used
- 📄 **Truly searchable PDF** — scan image + invisible real-text layer at true word positions, so **search, select and copy** work inside the PDF
- 📎 **Translation as last page** — optionally append the translation to your PDF
- ✏️ **Edit / copy / listen / save .txt** — recognized text is fully editable, with text-to-speech
- 💾 **Saves to Downloads** — PDFs and text files land in your phone's Downloads folder
- 🔒 **Private by design** — your photo never leaves your device; no server, no account, no tracking, no watermark
- 🌍 **Also runs in any browser** — open `index.html`, that's the whole program in one file

## ⬇️ Download

| Platform | File | Size |
|---|---|---|
| 🤖 Android 7.0+ | [**ScanTranslate.apk**](https://github.com/hasibdev786/hasib-developer-tools/raw/main/scantranslate/ScanTranslate.apk) | 6.3 MB |
| 🌐 Browser (phone/PC) | [`index.html`](index.html) | one file |

## 📲 Install

1. Download **ScanTranslate.apk** from the link above.
2. Tap the file on your Android phone.
3. If Android asks, allow **"Install unknown apps"** for your browser/file manager — this is normal for apps installed outside Google Play.
4. Open **ScanTranslate** and scan your first paper. No sign-up, nothing to configure.

## ▶️ How to use

1. **Add your paper** — tap to take/choose a photo, or drop an image. Add several pages if needed.
2. **Fix it** — Rotate / Enhance contrast if the photo is crooked or dark.
3. **Read the text** — choose English, فارسی, or both, then tap **Read text**.
4. **Use the text** — edit it, copy it, listen to it, or save it as `.txt`.
5. **Translate** — English ⇄ فارسی, online first, offline dictionary as fallback.
6. **Save searchable PDF** — optionally add the translation as the last page.

## 🧪 Real test results

Tested with the exact libraries the app ships, on the real sample documents in [`test/`](test/) — full details in [TEST-REPORT.md](TEST-REPORT.md).

| Test | Result |
|---|---|
| English OCR — crooked rental agreement photo | ✅ **94.0%** confidence, 87 words, 2.3s |
| Persian OCR — school notice | ✅ **86.0%** confidence, title + 3 of 4 lines correct |
| Searchable PDF | ✅ Text extracts back out — Ctrl+F proven |
| Offline dictionary EN→FA | ✅ Word-level, 216 entries, coverage reported honestly |
| APK signature | ✅ v1 + v2 + v3 verified, zipalign clean |

## ⚠️ Honest limits

- Printed text works best; handwriting is weak.
- Persian OCR is good on clear print but can miss a line.
- Offline translation knows common words only — full natural sentences need internet.
- Browser version downloads its libraries/language data once on first run; the Android app needs no internet for OCR.

## 🛠️ How it works

See [PLAN.md](PLAN.md) for the full map.

- **`index.html`** — the complete app: UI, page management, rotate/enhance, OCR wiring, translation, searchable-PDF writer.
- **OCR:** [Tesseract.js](https://github.com/naptha/tesseract.js) (open source) — every word with confidence + bounding box.
- **Searchable PDF:** jsPDF draws the scan, then writes each word as invisible text at its real coordinates.
- **`android/`** — Android shell packaging the same `index.html` into the APK with libraries + language data bundled, plus camera/gallery, Downloads saving, clipboard and native TTS. Build: `android/fetch-libs.sh` then `android/build-apk.sh`.
- **`test/`** — sample documents, OCR outputs, searchable-PDF proof and test scripts.

## 📁 Repository structure

```
scantranslate/
├── ScanTranslate.apk      ← ready Android app (download this)
├── index.html             ← whole program in one file (browser)
├── screenshots/           ← app screenshots above
├── android/               ← Android source + build scripts
├── test/                  ← samples, proofs, test scripts
├── PLAN.md                ← how it was built
└── TEST-REPORT.md         ← measured results
```

---

<div align="center">

**Built by Hasib Developer** — one new useful program every day.

[▶ YouTube @HasibDeveloper786](https://www.youtube.com/@HasibDeveloper786) · [🎬 Watch this build](https://youtu.be/ZPJGf68b4dM)

Free to use and share.

</div>
