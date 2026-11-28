# Syria Multi-Hazard Early Warning System (MoEDM)

Django dashboard for the Ministry of Emergency and Disaster Management:
10 priority hazards, 24 sub-hazards, 14 governorates, 4 alert levels
(Normal / Watch / Warning / Emergency). Built for many simultaneous visitors; see `docs/ARCHITECTURE.md`.

## 1. Run on your laptop (Anaconda Prompt)
```
conda create -n ews-syria python=3.12 -y
conda activate ews-syria
cd path\to\ews_syria
pip install -r requirements.txt
python manage.py makemigrations hazards
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/ (admin: /admin/). Keep the `hazards/migrations/` folder that `makemigrations` creates.
Run the tests: `python manage.py test`

## 2. Add the official logo
Save it as `static/img/logo.png`. A placeholder shield is shown until then.

## 3. Real data
```
python manage.py ingest csv --path sample_data\observations_sample.csv
python manage.py evaluate_alerts
```
CSV columns: `subhazard, governorate, observed_at, value` (codes as in `hazards/catalog.py`).
New sources (APIs, databases) = one small connector class (`hazards/connectors/`).
Forecasters can also issue alerts by hand in Admin → Alerts.

## 3b. Administrative boundaries (admin 0-3)
The maps show OCHA COD-AB boundaries: Admin 0 (country), Admin 1 (14 governorates, coloured by the highest alert
level), Admin 2 (districts) and Admin 3 (sub-districts), switched on/off in the map's layer box. Admin 2/3 load only
when switched on. Alerts exist per governorate, so districts and sub-districts show their governorate's alert level.

The files are read from the folder **`syr_admin_boundaries.geojson/`** inside the project folder (next to `manage.py`):
`syr_admin0.geojson`, `syr_admin1.geojson`, `syr_admin2.geojson`, `syr_admin3.geojson`. The location is relative to the
project (`BASE_DIR` in `settings.py`), so copy the whole project folder to another laptop or server and it still works.
To keep them elsewhere, set the `EWS_BOUNDARY_DIR` environment variable. Served at `/api/v1/boundaries/?level=N`.
To update, replace the files with a newer COD-AB download (same file names and `adm1_pcode` / `adm{n}_name` fields).
Source: UNCS / OCHA COD-AB, CC BY-IGO.

## 4. Test with many users (on your laptop)
```
pip install -r requirements-dev.txt
waitress-serve --threads=16 --port=8000 ews_syria.wsgi:application
locust -f locustfile.py --host http://127.0.0.1:8000
```
Open http://localhost:8089 and simulate e.g. 300 users. (Windows cannot run gunicorn; waitress is the equivalent.)

## 5. Publish for hundreds of users (Linux server with Docker)
```
cp .env.example .env        # edit secrets and host name
python manage.py makemigrations hazards   # once, on your laptop; commit the migrations folder
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_demo      # optional demo data
```
This starts PostgreSQL, Redis, the app (gunicorn), a scheduler (re-checks thresholds every 5 min, prunes old data)
and nginx. Check `http://SERVER/healthz/`. Then:
- put a TLS certificate on nginx (or a load balancer) and set `DJANGO_HTTPS=1`;
- back up the `pgdata` volume regularly;
- for higher load or high availability run 2+ `web` containers on separate servers behind a load balancer.

## 6. Important notes
- **Map tiles:** the public OpenStreetMap server is for light use. For a national dashboard use your own tile
  server or a commercial provider and set `EWS_TILE_URL`.
- **Libraries from CDNs** (Leaflet, Chart.js, fonts): download them into `static/vendor/` and change the links in
  `templates/base.html` if the server must work without public internet.
- **Thresholds and demo data** are placeholders. Calibrate with the technical agencies before operational use.
- Load figures in the architecture note are design targets; confirm on your own hardware with step 4.
