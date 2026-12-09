# barber-saas

Plataforma para crear la página web de una barbería con agenda de citas en línea, cobrada por membresía mensual.

## Qué incluye (MVP)

- **Página pública por barbería** en `/b/<slug>/`, generada a partir de plantillas (`classic`, `modern`) con los colores y datos de cada negocio.
- **Reserva de citas** en `/b/<slug>/reservar/`: horas libres calculadas según el horario, la duración del servicio y las citas existentes (sin cruces). Pide consentimiento de tratamiento de datos (Ley 1581 de 2012).
- **Panel del dueño** en `/panel/`:
  - **Agenda**: citas del día y cambio de estado.
  - **Mi página**: nombre, eslogan, descripción, logo, plantilla, colores, contacto y horario.
  - **Servicios** y **Barberos**: crear, editar, ocultar y eliminar (si tienen citas se desactivan en vez de borrarse).
  - Cada dueño solo puede ver y modificar su propia barbería.
- **Superadmin** en `/admin/`: alta de barberías, barberos, servicios y control de la membresía. Si la membresía queda cancelada o con pago pendiente, la página deja de mostrarse.

## Stack

Django 5 · HTMX · Tailwind CSS (compilado en local) · SQLite en desarrollo, PostgreSQL en producción · gunicorn + WhiteNoise.

## Arranque local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
npm install && npm run css:build
cp .env.example .env
python manage.py migrate
python manage.py seed_demo          # barbería demo: usuario demo / demo12345
python manage.py createsuperuser
python manage.py runserver
```

Abre http://localhost:8000/b/el-corte-fino/

Durante el desarrollo de estilos: `npm run css:watch`. El CSS compilado (`static/css/app.css`) se sube al repositorio: si cambias clases de Tailwind, ejecuta `npm run css:build` antes del commit.

## Pruebas

```bash
python manage.py test
```

## Despliegue en Railway

El proyecto se despliega con el `Dockerfile` (Railway lo detecta por `railway.json`). Al arrancar, `start.sh` aplica migraciones, crea el superusuario si no existe y levanta gunicorn. `/healthz/` responde al chequeo de salud.

1. Crea una cuenta en https://railway.com e inicia sesión con GitHub.
2. **New Project → Deploy from GitHub repo** y elige `barber-saas`.
3. En el mismo proyecto: **+ Create → Database → PostgreSQL**.
4. En el servicio `barber-saas`, pestaña **Variables**, agrega:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}` (referencia a la base de datos)
   - `DJANGO_DEBUG` = `0`
   - `DJANGO_SECRET_KEY` = una cadena larga y aleatoria
   - `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD`, `DJANGO_SUPERUSER_EMAIL`
5. Pestaña **Settings → Networking → Generate Domain** para obtener la URL pública.

Cada `push` a `main` vuelve a desplegar solo.

Si Railway no expone `RAILWAY_PUBLIC_DOMAIN` o usas un dominio propio, define `DJANGO_ALLOWED_HOSTS` y `DJANGO_CSRF_TRUSTED_ORIGINS` (este último con `https://`).

**Imágenes subidas:** el disco del contenedor se borra en cada despliegue. Para producción configura un almacenamiento compatible con S3 (por ejemplo Cloudflare R2) con las variables `S3_*` de `.env.example`.

## Próximos pasos

- Recordatorios por WhatsApp
- Cobro de membresía (Wompi / Mercado Pago)
- Dominio propio / subdominio por barbería
- Almacenamiento externo de imágenes (R2/S3)
