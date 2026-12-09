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

## Despliegue en Render

1. Crea una cuenta en https://render.com e inicia sesión con GitHub.
2. **New → Blueprint** y elige el repositorio `barber-saas`. Render lee `render.yaml` y crea la app web y la base de datos PostgreSQL.
3. Cuando lo pida, define `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD` y `DJANGO_SUPERUSER_EMAIL`: ese será tu usuario de `/admin/`.
4. Pulsa **Apply**. Cada `push` a `main` vuelve a desplegar solo.

`build.sh` instala dependencias, recopila estáticos, aplica migraciones y crea el superusuario si no existe.

**Imágenes subidas:** el disco de Render se borra en cada despliegue. Para producción configura un almacenamiento compatible con S3 (por ejemplo Cloudflare R2) con las variables `S3_*` de `.env.example`.

**Plan gratuito:** sirve para pruebas y demos. La app se suspende tras un rato sin visitas y tarda en despertar, y la base de datos gratuita tiene fecha de vencimiento. Revisa las condiciones vigentes en Render antes de poner clientes reales.

## Próximos pasos

- Recordatorios por WhatsApp
- Cobro de membresía (Wompi / Mercado Pago)
- Dominio propio / subdominio por barbería
- Almacenamiento externo de imágenes (R2/S3)
