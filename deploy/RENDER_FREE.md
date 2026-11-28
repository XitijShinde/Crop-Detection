# Deploy Kheti Check on Render (free plan)

The website runs on Render's free plan using the lightweight **ONNX** models. These give the same predictions as the PyTorch model: 236 of 236 official test images matched (`reports/onnx_parity.json`).

| Measured | Value |
|---|---|
| Memory | ~140 MB (free plan limit: 512 MB) |
| Time per photo | ~0.1 s on a full CPU core. Render's free plan gives 0.1 CPU, so expect about 1-2 s. |
| Packages installed on Render | `requirements-render.txt` only (no PyTorch, ~200 MB) |

**Free plan behaviour.** The service goes to sleep after a period with no visitors, about 15 minutes. The next visit wakes it up, which can take up to about a minute; after that it is fast again. This is fine for demos. For real farmers, upgrade to a paid plan; nothing else needs to change.

---

## Step 1A - Project already on GitHub (your case: `XitijShinde/Crop-Detection`)
Run these commands in the project folder:
```bat
git rm --cached dataset/PlantDoc-Dataset
git rm -r --cached tests/data
git add .
git commit -m "Add ONNX backend and Render free-tier deployment"
git push
```
The two `git rm --cached` lines only stop Git from tracking those folders. **They do not delete anything from your PC.**
- The first one removes a broken submodule link to the dataset, which could make Render's build fail.
- The second one stops uploading the third-party test images.

Then go to Step 2.

## Step 1B - New GitHub repository (one time)
1. Create a free account at https://github.com.
2. Create a **new repository**, e.g. `kheticheck`.
   - Choose **Private**.
   - Do **not** add a README, .gitignore or licence. The project already has them.
3. Open **Command Prompt** in the project folder (`C:\Users\Kshitij\Documents\CRP-DET00001`) and run:
   ```bat
   git init
   git add .
   git commit -m "Kheti Check - initial version"
   git branch -M main
   git remote add origin https://github.com/<your-username>/kheticheck.git
   git push -u origin main
   ```
   GitHub will ask you to sign in the first time.

   `.gitignore` already leaves out the 1.9 GB dataset, the virtual environment and the test images, so the upload is about 75 MB.

## Step 2 - Create the service on Render
1. Sign up at https://render.com. Choose **"Sign up with GitHub"**.
2. Click **New -> Blueprint**.
3. Choose your `kheticheck` repository. Allow Render access to it if asked.
4. Render reads `render.yaml` from the project and shows a service called **kheticheck** on the **Free** plan. Click **Apply** (or **Deploy Blueprint**).
5. Wait for the build to finish, about 3-5 minutes. The log should end with:
   ```
   Model backend: ONNX Runtime
   Serving on http://0.0.0.0:10000
   ```
6. Open your site at `https://kheticheck-xxxx.onrender.com`. The exact address is shown at the top of the service page.
7. Check `https://<your-address>/health`. It should show `"model_loaded": true`.

### If Blueprint is not available: manual setup
Click **New -> Web Service**, pick the repository, and set:

| Setting | Value |
|---|---|
| Runtime / Language | Python 3 |
| Build Command | `pip install -r requirements-render.txt` |
| Start Command | `python app.py` |
| Instance Type | Free |
| Environment variables | `PYTHON_VERSION=3.11.9`, `KHETI_HOST=0.0.0.0`, `KHETI_BACKEND=onnx`, `KHETI_THREADS=1` |
| Health Check Path | `/health` (under Advanced) |

## Step 3 - Updating the website later
Change files on your PC, then run:
```bat
git add .
git commit -m "Describe the change"
git push
```
Render rebuilds and redeploys automatically.

**If you retrain the model:** run `python training\export_onnx.py` before committing. This regenerates the `.onnx` files and re-checks that they match the PyTorch model.

---

## Troubleshooting
| Problem | Fix |
|---|---|
| First visit is very slow | The free service was asleep. Wait up to a minute; it is fast afterwards. |
| Build fails at `pip install` | Check that `requirements-render.txt` was pushed and that `PYTHON_VERSION` is set. |
| `/health` shows `"model_loaded": false` | The `models/` folder was not pushed. Check that `models/classifier.onnx` exists on GitHub. |
| "Could not reach the Kheti Check server" in the browser | The service is waking up or redeploying. Reload after a minute. |
| Out-of-memory message in the Render log | Make sure `KHETI_BACKEND=onnx` is set, so the PyTorch backend is not used. |

## Before sharing the link publicly
- An agronomist or KVK expert has reviewed the treatment guide (`reports/treatment_sources.md`).
- The PlantDoc image licence has been reviewed if the use is commercial.
- The free plan is for demos. For daily use by farmers, move to a paid instance so the site does not sleep.
