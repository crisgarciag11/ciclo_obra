# 🌿 RCD Barranquilla — Gestión de Residuos de Construcción y Demolición

Aplicación web para conectar generadores de RCD con las empresas autorizadas en Barranquilla.

---

## ⚡ Instalación rápida

```bash
# 1. Instalar la única dependencia
pip install flask

# 2. Ejecutar la aplicación
python app.py

# 3. Abrir en el navegador
#    http://localhost:5000
```

La base de datos SQLite (`rcd.db`) se crea automáticamente al iniciar.

---

## 🏗️ Los 5 Pilares Implementados

| # | Pilar | Descripción |
|---|-------|-------------|
| 1 | **Registro de Usuarios** | Personas naturales y empresas con autenticación por email/contraseña |
| 2 | **Sistema de Tickets** | Reportes de escombros con material, cantidad, almacenamiento y dirección |
| 3 | **Geolocalización** | Mapa Leaflet.js + geocodificación Nominatim gratuita |
| 4 | **Base de Datos Empresas** | 4 empresas autorizadas con contacto y portal de solicitud |
| 5 | **Matching + Mapa** | Tras el reporte: mapa con escombro + 4 empresas + distancias + selección |

---

## 📁 Estructura del Proyecto

```
rcd_app/
├── app.py                    # Backend Flask + SQLite
├── requirements.txt          # Dependencia: flask
├── rcd.db                    # Base de datos (se crea al correr)
└── templates/
    ├── base.html             # Plantilla base (CSS, navbar, Leaflet)
    ├── index.html            # Login
    ├── register.html         # Registro (persona / empresa)
    ├── dashboard.html        # Panel con historial de reportes
    ├── new_ticket.html       # Crear reporte + mapa interactivo
    ├── ticket_detail.html    # Ver reporte + mapa + seleccionar empresa
    └── empresas.html         # Directorio de las 4 empresas + mapa
```

---

## 🏭 Empresas Autorizadas (precargadas)

| # | Empresa | Teléfono |
|---|---------|----------|
| 1 | igNEO - Argos | +57 (314) 488-4194 |
| 2 | Triple A S.A E.S.P. | (01 800) 752-2222 |
| 3 | Interaseo S.A.S E.S.P. | (01 800) 042-3711 |
| 4 | Maraseo S.A.S | (035) 373-1655 |

---

## 🔧 Tecnologías

- **Backend**: Python 3 + Flask + SQLite (stdlib)
- **Frontend**: HTML5 + CSS3 + JavaScript (vanilla)
- **Mapas**: [Leaflet.js](https://leafletjs.com/) + [OpenStreetMap](https://www.openstreetmap.org/)
- **Geocodificación**: [Nominatim](https://nominatim.org/) (gratuito, sin API key)

---

## 🔐 Seguridad básica (versión prototipo)

- Contraseñas hasheadas con SHA-256
- Sesiones Flask con `secret_key`
- Tickets vinculados al `user_id` (no se puede ver ticket ajeno)

> **Para producción** se recomienda usar `bcrypt`, HTTPS, y variables de entorno para el `secret_key`.

---

## 📈 Próximos pasos sugeridos

- [ ] Notificaciones por correo al crear un ticket
- [ ] Panel de administrador para ver todos los reportes
- [ ] Exportar reportes a PDF
- [ ] Sistema de estados del ticket (pendiente → en proceso → completado)
- [ ] Migrar a PostgreSQL para producción
- [ ] Versión móvil / PWA
