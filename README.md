# Actividad-1-Proyecto-PSTII

Integrantes:
- Desire de la Hoz
- Jeniffer Fernandez
- Adrian Romero

Sistema de Monitoreo y Gestion Financieros -DolarSync- (aun en desarrollo)

DolarSync es una plataforma web integral diseñada para la gestión de reportes administrativos con integración en tiempo real a la tasa oficial del Banco Central de Venezuela (BCV). El sistema permite automatizar cálculos financieros y gestionar roles de usuario de forma jerárquica.

Características Principales
- Monitor en Tiempo Real: Scraping automático de la tasa del BCV.
- Gestión de Reportes: Registro, edición y seguimiento de casos médicos/administrativos.
- Control de Usuarios (CRUD): Panel administrativo para gestionar credenciales y niveles de acceso.
- Cálculo Automático: Conversión instantánea de montos USD a Bs. según la tasa del día.
- Exportación de Datos: Generación de reportes en formato Excel (exclusivo para Gerencia).

Seguridad por Roles:
- Administrador: Control total de usuarios.
- Gerente/Coordinador: Edición de reportes y descarga de data.
- Operador: Creación de reportes y visualización personal.

Tecnologías Utilizadas
- Backend: Python 3.x, Flask, Flask-Login.
- Base de Datos: MySQL / MariaDB.
- Frontend: HTML5, CSS3 (Diseño Moderno/Dark Mode), JavaScript (Fetch API).
- Scraping: BeautifulSoup4, Requests.
- Librerías Extra: Pandas, OpenPyXL (Excel).

Instalación y Configuración
1. Requisitos Previos
- Python instalado (v3.10 o superior).
- Servidor MySQL (XAMPP, WAMP o Docker).

2. Clonar y Preparar el Entorno
# Clonar el repositorio
- git clone https://github.com/tu-usuario/Proyecto -DolarSync.git
cd dolar-bcv-monitor

# Instalar dependencias
- pip install -r requirements.txt

3. Configuración de Base de Datos
- Base de Datos creada "data_sync_db", ubicado "Proyecto -DolarSync-\backend\sql\data_sync_db.sql", preparado para el importacion desde un gestor de base de datos local (XAMPP)

  
