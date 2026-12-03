# Despliegue de VHS Market en AWS (NN = 14)

Orden recomendado. Hostnames visibles en cada captura: `web-14` y `bd-14`.
Cambia `10.14.1.X` / `10.14.2.X` por las IP privadas reales de tus instancias.

## 0. Antes de empezar
- Repositorio de la app en GitHub (por ejemplo `vhs-market-14`). **Genera y sube las migraciones** (ver README, paso "Desarrollo local").
- Para instalar paquetes en `bd-14` necesitas la salida temporal a Internet (NAT o ruta transitoria). Al terminar, quítala y deja evidencia: tabla de rutas + `curl` fallido (P4).

## 1. bd-14 (subred privada) — PostgreSQL
```bash
sudo apt update && sudo apt install -y postgresql
sudo -u postgres psql -c "SHOW config_file;"    # ubica postgresql.conf
```
1. `postgresql.conf`: `listen_addresses = '10.14.2.X'` (IP privada de bd-14, no `*`).
2. `pg_hba.conf` (solo la web, con contraseña cifrada; elimina reglas más amplias que no uses):
   ```
   host  ti3062_14  vhs_app_14  10.14.1.X/32  scram-sha-256
   ```
3. Crear rol y base: edita la contraseña en `deploy/db_setup.sql` y ejecuta `sudo -u postgres psql -f db_setup.sql`.
4. `sudo systemctl restart postgresql`
5. UFW (coherente con el Security Group `sg-bd-14`):
   ```bash
   sudo ufw allow from 10.14.1.X to any port 5432 proto tcp
   sudo ufw allow from 10.14.1.X to any port 22 proto tcp    # SSH solo desde la web (bastión)
   sudo ufw enable
   ```
6. Respaldo diario: copia `deploy/respaldo_bd.sh` a `/usr/local/sbin/`, `sudo chmod 700`, y en `sudo crontab -e`:
   `0 2 * * * /usr/local/bin/respaldo-postgresql.sh >> /var/log/respaldo_bd.log 2>&1`
   Ejecútalo una vez a mano para la evidencia.
7. **Restauración probada** (evidencia):
   ```bash
   sudo -u postgres createdb ti3062_14_restaura
   sudo gunzip -c /respaldos/postgresql/ti3062_14_FECHA.sql.gz | sudo -u postgres psql -d ti3062_14_restaura
   sudo -u postgres psql -d ti3062_14_restaura -c "SELECT count(*) FROM usuarios;"
   sudo -u postgres dropdb ti3062_14_restaura
   ```

## 2. web-14 (subred pública) — Django + Gunicorn + Nginx
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nginx git postgresql-client
sudo mkdir -p /var/www/vhsmarket/{static,media}
cd /var/www/vhsmarket
sudo git clone https://github.com/TU_USUARIO/vhs-market-14.git app
sudo python3 -m venv venv
sudo venv/bin/pip install -r app/requirements.txt
```
Permisos (el servicio corre como `www-data`; el código queda de solo lectura para él):
```bash
sudo chown -R root:www-data /var/www/vhsmarket/app
sudo chmod -R o-rwx /var/www/vhsmarket/app
sudo chown -R www-data:www-data /var/www/vhsmarket/media /var/www/vhsmarket/static
sudo chmod 750 /var/www/vhsmarket/media
```
> Si tu endurecimiento de la Unidad 2 exige directorios por área (administración/desarrollo/auditoría), deja el código bajo el grupo de desarrollo y mantén `www-data` solo con lectura del código y escritura en `media/`.

Variables de entorno (secretos fuera del código):
```bash
sudo cp /var/www/vhsmarket/app/deploy/env.example /etc/vhsmarket.env
sudo chown root:www-data /etc/vhsmarket.env && sudo chmod 640 /etc/vhsmarket.env
python3 -c "import secrets; print(secrets.token_urlsafe(50))"    # pégalo en DJANGO_SECRET_KEY
sudo nano /etc/vhsmarket.env
```
Preparar la aplicación (con las variables cargadas):
```bash
cd /var/www/vhsmarket/app
set -a; source /etc/vhsmarket.env; set +a
sudo -E ../venv/bin/python manage.py migrate
sudo -E ../venv/bin/python manage.py collectstatic --noinput
sudo -E ../venv/bin/python manage.py cargar_categorias
sudo -E ../venv/bin/python manage.py createsuperuser     # cuenta con rol administrador
sudo -E ../venv/bin/python manage.py check --deploy
```
Servicio y Nginx:
```bash
sudo cp deploy/gunicorn-vhsmarket.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now gunicorn-vhsmarket
sudo cp deploy/nginx-vhsmarket.conf /etc/nginx/sites-available/vhsmarket
sudo ln -sf /etc/nginx/sites-available/vhsmarket /etc/nginx/sites-enabled/vhsmarket
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```
UFW (coherente con `sg-web-14`):
```bash
sudo ufw allow 80/tcp && sudo ufw allow 443/tcp
sudo ufw allow from TU_IP_ADMIN to any port 22 proto tcp
sudo ufw enable
```

## 3. HTTPS (RNF-06)
- **Con dominio propio** apuntando a la IP elástica: `sudo apt install certbot python3-certbot-nginx && sudo certbot --nginx`.
- **Sin dominio** (solo DNS de EC2): certificado autofirmado en `/etc/ssl/vhsmarket/`, activar el bloque 443 de `nginx-vhsmarket.conf`. El navegador mostrará advertencia; documéntalo como limitación.
- Cuando HTTPS funcione deja `USE_HTTPS=1` y reinicia el servicio. Si aún no, pon `USE_HTTPS=0` (con 1 y sin TLS el sitio redirige en bucle).

## 4. Correo de recuperación
Los Learner Lab suelen bloquear SES y el puerto 25. Opciones:
1. SMTP externo por 587 (por ejemplo Gmail con *contraseña de aplicación*): ya está en `env.example`.
2. Si el SMTP falla, la app responde igual (no revela si el correo existe) y registra el error en `journalctl -u gunicorn-vhsmarket`. Para la demo puedes usar `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`: el enlace aparece en el log. Documéntalo como limitación del entorno.

## 5. Pruebas de la pauta que toca esta aplicación
| ID | Comando (ejemplo) |
|----|-------------------|
| P1 | Desde tu PC: abrir `http://IP_PUBLICA/`, registrarte, publicar una cinta y verla listada |
| P2 | `nmap -Pn -p 22,3306,5432 IP_PRIVADA_BD` desde Internet → sin respuesta (no tiene IP pública) |
| P3 | En web-14: `PGPASSWORD=... psql -h 10.14.2.X -U vhs_app_14 -d ti3062_14 -c '\dt'` → OK. Desde otro host → rechazado |
| P4 | En bd-14: `curl -m 5 https://example.com` y `ping -c2 8.8.8.8` → fallan |

## 6. Actualizar la aplicación
```bash
cd /var/www/vhsmarket/app && sudo git pull
set -a; source /etc/vhsmarket.env; set +a
sudo -E ../venv/bin/pip install -r requirements.txt
sudo -E ../venv/bin/python manage.py migrate && sudo -E ../venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart gunicorn-vhsmarket
```

## 7. Hallazgos/limitaciones útiles para el informe
- El rol de BD es dueño de `ti3062_14` para poder ejecutar migraciones (no tiene `ALL` global, solo sobre su base). Mejora: separar un rol de migraciones y otro de ejecución con `SELECT/INSERT/UPDATE/DELETE`.
- No hay límite de intentos de login (mejora: `django-axes` o regla de Nginx `limit_req`) → NIST AC-7.
- Las imágenes viven en el disco de `web-14`; el snapshot del volumen las cubre, pero no hay replicación (mejora: S3) → CP-9.
- Bootstrap y fuentes se cargan desde CDN sin SRI (mejora: servirlos localmente).
