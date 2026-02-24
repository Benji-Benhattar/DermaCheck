<p align="center">
  <img src="app/src/main/assets/logo.svg" alt="DermaCheck" width="340">
</p>

<p align="center">
  <strong>AI-powered skin lesion screening app built with MedGemma</strong><br>
  Submission for the <a href="https://www.kaggle.com/competitions/medgemma">Kaggle MedGemma Competition</a>
</p>

---

## Screenshots

<p align="center">
  <img src="screenshots/home.jpeg" width="230" alt="Home screen">&nbsp;&nbsp;
  <img src="screenshots/picker.jpeg" width="230" alt="Camera/Gallery picker">&nbsp;&nbsp;
  <img src="screenshots/analysis.jpeg" width="230" alt="Analysis results">
</p>

## Disclaimer

DermaCheck is a research and educational project. It is **not a medical device** and should never replace professional medical advice. Always consult a board-certified dermatologist for any skin concerns.

## How It Works

DermaCheck is a lightweight Android app that lets users photograph a skin lesion and get an instant AI-generated screening report. The heavy lifting happens server-side on a Hugging Face Space running **Google's MedGemma 4B** model.

1. User snaps a photo or picks one from their gallery
2. The image is uploaded to a Hugging Face Space backend
3. MedGemma analyzes the lesion and returns a structured report — risk level, visual description, differential diagnoses, warning signs, and next steps
4. Results are displayed in the app with a color-coded risk badge

## Architecture

```
┌──────────────┐        HTTPS        ┌─────────────────────┐       inference       ┌────────────┐
│  Android App │  ──────────────────> │   Hugging Face      │  ──────────────────>  │  MedGemma  │
│  (WebView)   │  <────────────────── │   Space (Gradio)    │  <──────────────────  │  4B-IT     │
└──────────────┘    SSE streaming     └─────────────────────┘     GPU (ZeroGPU)     └────────────┘
```

The Android app is a single-activity WebView wrapper around a self-contained HTML/JS frontend. No native ML dependencies — everything runs through the Gradio API.

## Project Structure

```
DermaCheck-Kaggle/
├── backend/
│   ├── app.py                   # Gradio + MedGemma backend (runs on HF Spaces)
│   └── requirements.txt
├── app/
│   ├── build.gradle
│   ├── proguard-rules.pro
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/com/dermexplain/
│       │   └── MainActivity.kt  # WebView host activity
│       ├── assets/
│       │   ├── index.html       # Full app UI (HTML/CSS/JS)
│       │   └── logo.svg
│       └── res/
│           ├── values/strings.xml
│           └── xml/file_paths.xml
├── build.gradle                 # Root Gradle config
├── settings.gradle
├── gradle.properties
├── gradlew / gradlew.bat
├── gradle/wrapper/
├── dermacheck.apk              # Pre-built debug APK (~5.3 MB)
└── screenshots/
```

## Running the Backend

The backend is designed to run as a **Hugging Face Space** with GPU access (ZeroGPU).

1. Create a new Space on [huggingface.co](https://huggingface.co/new-space) — select **Gradio** as the SDK
2. Upload `backend/app.py` and `backend/requirements.txt`
3. The Space will install dependencies and start the Gradio server automatically
4. Update `BASE_URL` in `app/src/main/assets/index.html` to point to your Space URL

The backend uses the `@spaces.GPU` decorator to request a GPU only during inference, which keeps costs at zero on the free tier.

## Building the App

**Pre-built APK:** A ready-to-install debug APK is included at `dermacheck.apk` (~5.3 MB). Just transfer it to an Android device and install.

**Build from source:**

```bash
./gradlew assembleDebug
```

The output APK will be at `app/build/outputs/apk/debug/app-debug.apk`.

Requirements:
- Android SDK with API level 24+ (Android 7.0)
- Java 17

## Technical Details

| Component | Details |
|-----------|---------|
| **Model** | [google/medgemma-4b-it](https://huggingface.co/google/medgemma-4b-it) |
| **Backend** | Gradio on Hugging Face Spaces (ZeroGPU) |
| **App** | Android WebView, minSdk 24, targetSdk 35 |
| **Frontend** | Single-file HTML/CSS/JS (~275 lines) |
| **APK size** | ~5.3 MB |
| **Inference** | ~10-30 seconds per image |

## Future Improvements

- Offline mode with a smaller on-device model
- History of past scans with side-by-side comparison over time
- Multi-image input for tracking lesion changes
- Localization for non-English speakers
- Integration with health record apps for sharing results with doctors

## License

This project was built for the Kaggle MedGemma competition. MedGemma is provided by Google under its own [license terms](https://huggingface.co/google/medgemma-4b-it).
