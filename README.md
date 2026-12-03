# VHS Market

Plataforma de compra y venta de cintas VHS (compras simuladas, sin pagos reales).
Proyecto integrador TI3062 · Aplicación del caso (NN = 14) · Autor: Benjamin Alejandro Márquez Duque.

**Stack:** Django 5.2 · PostgreSQL · Bootstrap 5 · Nginx + Gunicorn · Ubuntu Server (AWS EC2).

## Funcionalidades
- Registro, inicio/cierre de sesión, perfil editable y recuperación de contraseña con enlace de un solo uso.
- Catálogo público con búsqueda por nombre, filtro por categoría y precio, y orden (precio, A-Z, Z-A).
- Publicar, editar y eliminar cintas (imagen desde el computador, varias categorías).
- Carrito persistente, compra simulada atómica (sin doble venta) con varios vendedores.
- Historial de compras (con filtro por fechas) y de ventas, con comprador/vendedor, fecha y hora.
- Panel de administración: retirar publicaciones con motivo, ver usuarios, gestionar categorías.

## Música y sonido
Tema synthwave con fondo animado, transiciones y efectos suaves. Los botones de sonido (abajo a la derecha) arrancan apagados.
Para usar una canción propia, copia `musica.mp3` en `static/audio/` (ver `static/audio/LEEME.txt`); si no existe se usa un loop sintetizado.

## Desarrollo local
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp deploy/env.example .env       # en local basta con DJANGO_DEBUG=1 (usa SQLite si no hay DB_NAME)
python manage.py makemigrations cuentas catalogo carrito compras   # genera migrations/ -> hacer commit
python manage.py migrate
python manage.py cargar_categorias
python manage.py createsuperuser   # rol administrador
python manage.py test              # pruebas de compra, permisos y contraseñas
python manage.py runserver
```
> `makemigrations` debe ejecutarse **una vez** y las migraciones subirse al repositorio: el servidor solo corre `migrate`.

## Despliegue
Ver [`deploy/DESPLIEGUE.md`](deploy/DESPLIEGUE.md).

## Seguridad (resumen)
Contraseñas con hash PBKDF2, CSRF, validación en servidor, control de propiedad en cada vista, bloqueo de filas y restricción única en BD
para evitar doble venta, tokens de recuperación guardados como hash, secretos solo por variables de entorno, usuario de BD exclusivo.
