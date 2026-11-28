FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt requirements-prod.txt ./
RUN pip install --no-cache-dir -r requirements-prod.txt
COPY . .
RUN DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput \
 && useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
# gthread workers: 4 processes x 4 threads. Pages are served from cache, so this
# comfortably handles hundreds of simultaneous visitors; raise --workers for more.
CMD ["gunicorn", "ews_syria.wsgi:application", "--bind", "0.0.0.0:8000", \
     "--worker-class", "gthread", "--workers", "4", "--threads", "4", \
     "--timeout", "30", "--max-requests", "2000", "--max-requests-jitter", "200", \
     "--access-logfile", "-"]
