# MedBuddy setup and deployment guide

This folder contains the complete beginner-ready MedBuddy project. You can run the app without a Groq key and use its built-in topic notes, sample dictionary, and offline quiz/flashcard content. Add a private key to enable AI explanations and generated study sets.

## Project folder structure

```text
medbuddy/
├── .gitignore
├── .streamlit/
│   └── secrets.toml       # Local private key file; excluded from Git
├── app.py                 # Complete Streamlit application
├── requirements.txt       # Python packages
└── SETUP_GUIDE.md         # This guide
```

The app creates `study_notes.json` next to `app.py` after you save a note. That file is excluded from Git because notes are personal and local to this simple app.

## 1. Create a Groq account

Open [Groq Console](https://console.groq.com/) and create an account or sign in. Follow the account verification steps shown there.

## 2. Generate a private API key

In the Groq Console, open the API keys area and create a key. Copy it once and keep it private. Do not paste it into `app.py`, a public chat, or a public GitHub repository. The app prefers `openai/gpt-oss-120b` and tries `llama-3.3-70b-versatile` if the preferred model is unavailable.

## 3. Create a project folder

On your computer, make a folder named `medbuddy`. Copy the provided `app.py`, `requirements.txt`, `.gitignore`, and `SETUP_GUIDE.md` into it. Create a folder inside it named `.streamlit`.

## 4. Save the app and package list

Save the application as exactly `app.py` and the package list as exactly `requirements.txt`. In `.streamlit`, create a file named `secrets.toml` with this exact format:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

Replace only the example text between the quotation marks with your private key. Keep `.streamlit/secrets.toml` out of GitHub. The included `.gitignore` already excludes it. Never remove that exclusion or upload the secrets file. If you accidentally publish a key, revoke it in Groq Console and create a new one.

## 5. Install Python and the packages

Install Python 3.10 or later from [python.org](https://www.python.org/downloads/). On Windows, select the option to add Python to PATH during installation. Open PowerShell (Windows) or Terminal (macOS/Linux), move into the `medbuddy` folder, and run:

```text
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```text
# macOS or Linux
source .venv/bin/activate
```

Then install the listed packages:

```text
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, you can use `\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `\.venv\Scripts\python.exe -m streamlit run app.py` without activating it.

## 6. Run MedBuddy locally

From the project folder, with the environment activated, run:

```text
streamlit run app.py
```

Your browser should open the app. If it does not, copy the local address printed in the terminal (usually `http://localhost:8501`) into your browser. If you have not added a valid key yet, AI generation will show a helpful message and the built-in learning content will still be available.

## 7. Create a GitHub repository

Sign in to [GitHub](https://github.com/), choose **New repository**, enter a name such as `medbuddy`, and create the repository. A public repository is convenient for Streamlit Community Cloud, but never include your API key.

## 8. Upload the project files

On the new repository page, choose **Add file → Upload files**. Upload `app.py`, `requirements.txt`, `.gitignore`, and `SETUP_GUIDE.md`. Also upload the `.streamlit` folder structure only if it does not contain your real secret. Do **not** upload `.streamlit/secrets.toml`; `.gitignore` protects it when using Git, but GitHub's web upload does not always apply local ignore rules. You can create the `.streamlit` folder later in GitHub if needed, but it is not required for cloud secrets. Commit the files to the repository.

## 9. Deploy with Streamlit Community Cloud

Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in using GitHub. Choose **Create app**, select your repository and branch, and set the main file path to `app.py`. Start deployment.

## 10. Add the API key in Streamlit Secrets

In the deployment settings' **Secrets** field (often under **Advanced settings**), paste the TOML entry below, replacing the sample text with your private key:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

Save the settings. Streamlit stores this secret for the app without putting it in your repository. Do not add a key to a source file or commit a local `secrets.toml` file.

## 11. Restart and test the deployed app

Use the app's **Manage app** controls to restart it if the new secret does not take effect immediately. Open the public app link and check the topic pages, study buddy, quiz, flashcards, dictionary, and notes. Try a built-in topic first, then try AI generation. If AI does not respond, check that the secret name is exactly `GROQ_API_KEY`, the key is valid, and your Groq account has available quota. The topic library and offline quiz/flashcard features work without the AI service.

## Notes and educational use

Notes are stored as JSON on the app's local disk. Streamlit Community Cloud may replace or reset that disk during restarts or redeployments, so this version is not durable cloud storage and is not shared safely among multiple users. Keep a separate copy of important notes. MedBuddy is for education only; it does not provide diagnosis, prescriptions, or treatment recommendations and does not replace a qualified medical professional.
