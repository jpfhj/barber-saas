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

Django 5 · HTMX · Tailwind CSS (compilado en local) · SQLite en desarrollo (PostgreSQL en producción).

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

Durante el desarrollo de estilos: `npm run css:watch`.

## Pruebas

```bash
python manage.py test
```

## Próximos pasos

- Recordatorios por WhatsApp
- Cobro de membresía (Wompi / Mercado Pago)
- Dominio propio / subdominio por barbería
- Despliegue con PostgreSQL
