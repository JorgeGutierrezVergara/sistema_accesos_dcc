# 🧩 Control de Accesos DCC

🎯 **Sistema de Control de Accesos del DCC**  
Este sistema gestiona el **control de accesos físicos mediante tecnología RFID** para las instalaciones del DCC (Departamento de Ciencias de la Computación, Universidad de Chile). Permite administrar qué personas tienen acceso a diferentes zonas del edificio, integrándose automáticamente con el sistema académico MUFASA para mantener actualizados los permisos de estudiantes y académicos.

---

## 🚀 ¿Qué incluye este sistema?

- **Gestión de zonas de acceso**: Control granular de diferentes áreas del edificio DCC.
- **Autenticación RFID**: Sistema de tokens RFID vinculados a personas para control de acceso físico.
- **Integración con MUFASA**: Sincronización automática de datos de estudiantes y académicos desde el sistema universitario.
- **Gestión automática de grupos**: Los estudiantes DCC son automáticamente asignados a grupos con permisos específicos.
- **Control de acceso por cursos**: Estudiantes de cursos específicos (CC3001, CC3101) obtienen acceso automático.
- **Interfaz web de administración**: Panel para gestionar usuarios, grupos, zonas y permisos de acceso.
- **API REST**: Endpoints para integración con sistemas externos y dispositivos de control de acceso.

---

## 📦 Clonación del repositorio

Para obtener una copia funcional del proyecto, **no olvides clonar el repositorio con sus submódulos**. Esto es importante, ya que incluye dependencias adicionales necesarias para que todo funcione correctamente (como la conexión con Pasaporte y utilidades compartidas).

```bash
git clone --recursive https://github.com/DCC-FCFM-UCHILE/is2025_control_acceso.git
```

---

## ⚙️ Ejecución del proyecto

Una vez clonado el repositorio, entra al directorio `.docker/` y ejecuta:

```bash
# no olvidar el _ ya que para nosotros significa (local)
make _build
```

Este comando se encargará de construir la imagen, levantar los servicios de Docker y dejar el entorno listo para usar.

Una vez finalizado, deberías ver algo como lo siguiente:

```
[+] Running 3/3
 ✔ Network control_acceso_default  Created
 ✔ Container postgresql               Healthy
 ✔ Container is2025_control_acceso        Started
```

Puedes verificar los contenedores con:

```bash
docker ps
```

Ejemplo de salida:

```
CONTAINER ID   IMAGE                      COMMAND                  CREATED          STATUS                    PORTS                                            NAMES
cfa17ae1392b   is2025_control_acceso-django   "sh -c 'python -m de…"   11 seconds ago   Up Less than a second     0.0.0.0:5678->5678/tcp, 0.0.0.0:8000->8000/tcp   is2025_control_acceso
3857b1945b6f   postgres:13.3              "docker-entrypoint.s…"   11 seconds ago   Up 11 seconds (healthy)   5432/tcp                                         postgresql
```

Para acceder al contenedor principal, puedes usar:

```bash
make ssh
```

Y ejecutar los siguientes comandos dentro del contenedor para aplicar las migraciones:

```bash
python manage.py makemigrations
python manage.py migrate
```

Ejemplo de salida esperada (resumen):

```
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying contenttypes.0002_remove_content_type_name... OK
  Applying auth.0001_initial... OK
  ...
  Applying polls.0001_initial... OK
  Applying sessions.0001_initial... OK
```

Luego puedes cargar datos de prueba:

```bash
make loaddata
```

Este comando ejecutará:

```bash
python manage.py loaddata _fixtures/users.json
python manage.py loaddata _fixtures/zones.json
python manage.py loaddata _fixtures/groups.json
```

Resultado:

```
Installed 1 object(s) from 1 fixture(s)
Installed 5 object(s) from 1 fixture(s)
Installed 3 object(s) from 1 fixture(s)
```

---

## 🌐 Acceso vía navegador

Finalmente, abre tu navegador y accede a:

```
http://localhost:8000/
```

¡Listo! Ya tienes el sistema de control de accesos en funcionamiento localmente y puedes comenzar a administrar usuarios, grupos y permisos de acceso.

---

## 🙋‍♀️ ¿Tienes dudas o necesitas ayuda?

💬 **Este sistema está pensado para facilitar la gestión de accesos en el DCC.**  
Si tienes preguntas sobre el funcionamiento del sistema o deseas proponer mejoras, no dudes en abrir un issue 🐛 o contactar al equipo de desarrollo 👥.

---

## 🏁 Control de accesos DCC

Este sistema permite una gestión eficiente y segura de los accesos físicos al Departamento de Ciencias de la Computación, manteniendo la seguridad de las instalaciones mientras facilita el acceso autorizado a estudiantes, académicos y personal administrativo.
