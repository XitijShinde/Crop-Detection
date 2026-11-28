# Kheti Check - Deployment Plan

## What the app needs (measured)
| Item | Value |
|---|---|
| Model files (`models/`) | 36 MB |
| Code, data, templates | < 1 MB |
| Memory while running | ~510 MB |
| Time per photo (CPU only, no GPU) | ~80 ms |
| GPU | not needed |
| Stored user data | none. Photos are processed in memory and never saved. |

**Recommended server:** 2 vCPU, 2 GB RAM, 20 GB disk, Ubuntu 24.04, in an Indian region (Mumbai, Hyderabad or Bangalore) for speed.

**Not needed on the server:** the dataset (`dataset/`) and the test images (`tests/data/`). These are only for training and testing.

---

## Step 0 - Before any public launch (required)
1. **Agronomist / KVK review of the treatment guide.** Have an expert check `data/treatment_recommendations.json` and `reports/treatment_sources.md`, then update `review_status` in the JSON.
2. **Licence check.** PlantDoc images come from the internet. Get the CC BY 4.0 caveat reviewed before any *commercial* use.
3. **Privacy notice.** Add one line to the About page: "Photos are analysed and immediately discarded; nothing is stored."
4. **Domain name**, e.g. `kheticheck.in`, if the app will be public.
5. **Tests.** Run `python -m pytest tests`; all must pass.

---

## Option A - Office / KVK demo on a local network (free, ~15 minutes)
Use this when phones and the PC are on the **same Wi-Fi**, for example at a client demo.

1. On the Windows PC, open Command Prompt in the project folder and run:
   ```bat
   set KHETI_HOST=0.0.0.0
   START.bat
   ```
2. Allow Python through Windows Firewall when Windows asks ("Private networks").
3. Find the PC's IP address with `ipconfig`. Look for the IPv4 address, e.g. `192.168.1.20`.
4. On a phone, open **http://192.168.1.20:5000**.

The connection is plain HTTP and works only on that Wi-Fi network. This is not for public use.

---

## Option B - Public website on a cloud server (recommended)
Typical cost is a small VM (roughly US$10-15 per month, depending on provider) plus a domain. Suitable providers include AWS Lightsail/EC2, DigitalOcean, Azure and Google Cloud, all of which have Indian regions.

### B1. Prepare the code
1. Put the project in a private Git repository, e.g. on GitHub.
   - **Include:** `app.py`, `src/`, `data/`, `templates/`, `static/`, `models/`, `requirements.txt`, `deploy/` and `reports/`.
   - **Exclude:** `dataset/`, `.venv/`, `tests/data/`. Add them to `.gitignore`.

### B2. Create the server
1. Create an Ubuntu 24.04 VM with 2 GB RAM.
2. Point the domain's **A record** to the VM's public IP.
3. Open the firewall for ports 22, 80 and 443 only:
   ```bash
   sudo ufw allow OpenSSH && sudo ufw allow 'Nginx Full' && sudo ufw enable
   ```

### B3. Install the app
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nginx certbot python3-certbot-nginx git
sudo useradd -r -m -d /opt/kheticheck kheti
sudo -u kheti git clone <your-repo-url> /opt/kheticheck
cd /opt/kheticheck
sudo -u kheti python3 -m venv .venv
# CPU-only PyTorch (much smaller than the default CUDA build on Linux)
sudo -u kheti .venv/bin/pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
sudo -u kheti .venv/bin/pip install -r requirements.txt
```

### B4. Run it as a service (starts automatically, restarts if it crashes)
```bash
sudo cp deploy/kheticheck.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now kheticheck
curl http://127.0.0.1:5000/health        # expect "model_loaded": true
```

### B5. Public access with HTTPS
1. Copy the Nginx config into place:
   ```bash
   sudo cp deploy/nginx-kheticheck.conf /etc/nginx/sites-available/kheticheck
   ```
2. Edit the domain name in that file.
3. Enable the site and reload Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/kheticheck /etc/nginx/sites-enabled/
   sudo nginx -t && sudo systemctl reload nginx
   ```
4. Get a free HTTPS certificate, which renews automatically:
   ```bash
   sudo certbot --nginx -d kheticheck.example.in
   ```

The Nginx config also does the following:
- limits uploads to 11 MB
- rate-limits analyses to 30 per minute per visitor
- compresses pages
- caches static files

### B6. Monitoring and maintenance
- **Uptime:** a free monitor (e.g. UptimeRobot) on `https://<domain>/health`, with email alerts.
- **Logs:** `journalctl -u kheticheck -f`.
- **Updating the app:**
  ```bash
  cd /opt/kheticheck && sudo -u kheti git pull && sudo systemctl restart kheticheck
  ```
- **Updating the model:** retrain on a GPU PC (README section 6), commit the new `models/` folder, pull and restart.
- **Security updates:** run `sudo apt upgrade` monthly. Enable `unattended-upgrades`.
- **Backups:** the server holds no user data, so the Git repository is the backup.

### Capacity
At ~80 ms per photo, one 2-vCPU server handles roughly 10 analyses per second at peak. That is far more than a typical KVK or district rollout needs. If traffic grows, move to a larger VM first, then run 2 VMs behind a load balancer.

---

## Option C - Render free plan (ready to use)
The app now runs with lightweight ONNX models, which use about 140 MB of memory, so it fits Render's free plan. Follow **`deploy/RENDER_FREE.md`**.

## Option D - Other managed platforms (Railway, etc.)
These run `python app.py` from your Git repository with no server administration.

- Set environment variable `KHETI_HOST=0.0.0.0`. Set `KHETI_PORT` to the port the platform provides.
- With the ONNX backend (`KHETI_BACKEND=onnx`, install `requirements-render.txt`) the app needs only ~140 MB of memory, so 512 MB plans are enough.
- Free tiers often sleep when idle, so the first visit after a pause is slow.

**Not suitable:** serverless functions (AWS Lambda, Vercel). The PyTorch package is too large and cold starts are slow.

---

## Launch checklist
- [ ] Agronomist / KVK sign-off on the treatment guide
- [ ] Licence review done
- [ ] Privacy line added
- [ ] HTTPS working; `/health` returns `model_loaded: true`
- [ ] Tested on real Android phones (Chrome) in English, Hindi and Marathi, using camera upload, a leaf photo and a non-leaf photo
- [ ] Uptime monitor configured
- [ ] KVK / helpline contact shown for farmers
