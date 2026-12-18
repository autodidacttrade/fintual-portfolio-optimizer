# Portfolio Optimizer API

API REST desarrollada en Python con Django REST Framework para optimizar la distribución de pesos de un portafolio de activos financieros utilizando el modelo de optimización de Markowitz.

## 1. Tecnologías

- Python 3.13
- Django 6.1.4
- Django REST Framework 3.18.3
- NumPy 2.2.6
- Pandas 2.3.3
- SciPy 1.16.1
- Pytest 9.2.0

## 2. Método de optimización

Se utiliza el modelo de media-varianza de Markowitz.

El objetivo es maximizar el rendimiento esperado del portafolio, sujeto a un límite máximo de riesgo y restricciones sobre la distribución de los activos.

La formulación es:

Maximizar:

\[
\mu^T w
\]

Sujeto a:

\[
w^T \Sigma w \leq risk\_level^2
\]

\[
\sum_{i=1}^{n} w_i = 1
\]

\[
0 \leq w_i \leq max\_weight
\]

Donde:

- \(w\): pesos asignados a cada activo.
- \(\mu\): rendimiento esperado de cada activo.
- \(\Sigma\): matriz de covarianza de los rendimientos.
- `risk_level`: volatilidad anual máxima permitida.
- `max_weight`: peso máximo permitido por activo.

Los rendimientos y la matriz de covarianza se anualizan utilizando 252 días de negociación.

La optimización se realiza en dos etapas:

1. Se calcula primero el portafolio de mínima varianza para comprobar que el límite de riesgo sea alcanzable.
2. Se maximiza el rendimiento esperado respetando el límite de riesgo y las restricciones de los pesos.

Se utiliza SLSQP de SciPy como método de optimización numérica.

## 3. Endpoint principal

**POST** `/optimize-portfolio/`

La API recibe datos mediante `multipart/form-data`.

### Parámetros

| Parámetro | Tipo | Descripción |
|---|---|---|
| `file` | CSV | Archivo con los rendimientos históricos de los activos. |
| `risk_level` | Float | Volatilidad anual máxima permitida. |
| `max_weight` | Float | Peso máximo permitido por activo, entre 0 y 1. |

### Formato del CSV

La primera columna debe contener las fechas en formato `YYYY-MM-DD`. Las columnas restantes representan los activos financieros.

Ejemplo:

```csv
date,ASSET_A,ASSET_B,ASSET_C
2024-01-01,0.010,0.020,0.015
2024-01-02,0.020,0.010,0.012
2024-01-03,0.015,0.018,0.010
```

Los rendimientos deben expresarse en formato decimal.

## 4. Ejemplo de solicitud

Desde un entorno local:

```bash
curl -X POST http://127.0.0.1:8000/optimize-portfolio/ \
  -F "file=@files/returns.csv" \
  -F "risk_level=1.0" \
  -F "max_weight=0.30"
```

## 5. Respuesta JSON

Ejemplo ilustrativo:

```json
{
  "optimal_portfolio": {
    "ASSET_A": 0.30,
    "ASSET_B": 0.25,
    "ASSET_C": 0.20,
    "ASSET_D": 0.25
  }
}
```

Los pesos devueltos representan la proporción del capital asignada a cada activo.

## 6. Validaciones

La API comprueba:

- Que se proporcione un archivo CSV.
- Que `risk_level` sea un número positivo.
- Que `max_weight` esté entre 0 y 1.
- Que existan columnas de activos.
- Que las fechas sean válidas y no estén duplicadas.
- Que los rendimientos sean numéricos y finitos.
- Que existan suficientes observaciones.
- Que las restricciones de pesos permitan construir un portafolio factible.
- Que el límite de riesgo sea alcanzable.

Los errores de validación se devuelven mediante respuestas HTTP 400.

## 7. Health Check

**GET** `/api/health/`

Permite verificar que el servicio está funcionando.

Respuesta:

```json
{
  "status": "success",
  "message": "Portfolio Optimizer API is running"
}
```

## 8. Despliegue y acceso público

El servicio se encuentra desplegado en un VPS con Windows Server 2022.

La arquitectura de acceso es:

`Internet -> HTTPS ngrok -> Proxy inverso Node.js (PM2) -> Django REST Framework`

El proxy Node.js utiliza el prefijo `/portfolio` para dirigir las solicitudes al servicio Django, que escucha internamente en el puerto `8010`.

### Configuración de puertos

Se utilizan puertos diferentes para separar los entornos de ejecución:

- **Puerto 8000:** utilizado para ejecutar y probar la API durante el desarrollo local.
- **Puerto 8010:** utilizado en el VPS para ejecutar la instancia desplegada de Django, evitando conflictos con otros servicios existentes en el servidor.

El proxy inverso Node.js recibe las solicitudes públicas y las redirige al puerto interno `8010`. Por tanto, los clientes externos no necesitan conocer ni acceder directamente a ese puerto.

### Endpoint público

**POST**

https://glorify-womb-punk.ngrok-free.dev/portfolio/optimize-portfolio/

### Health Check público

**GET**

https://glorify-womb-punk.ngrok-free.dev/portfolio/api/health/

### Ejemplo de solicitud desde otra computadora

```bash
curl -X POST "https://glorify-womb-punk.ngrok-free.dev/portfolio/optimize-portfolio/" \
  -F "file=@returns.csv" \
  -F "risk_level=1.0" \
  -F "max_weight=0.30"
```

El archivo `returns.csv` debe existir en el equipo desde el cual se envía la solicitud.

La disponibilidad de la URL pública depende de que el servicio del VPS, el proxy y el túnel ngrok estén activos.

## 9. Instalación y ejecución local

Clonar el repositorio:

```bash
git clone <REPOSITORY_URL>
cd fintual-portfolio-optimizer
```

Crear y activar un entorno virtual en Windows utilizando Python 3.13:

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
pip install -r requirements.txt
```

Crear un archivo `.env` en la raíz del proyecto:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,testserver
```

Ejecutar las migraciones:

```powershell
python manage.py migrate
```

Iniciar el servidor local:

```powershell
python manage.py runserver 127.0.0.1:8000
```

La API estará disponible en:

`http://127.0.0.1:8000/`

El Health Check local estará disponible en:

`http://127.0.0.1:8000/api/health/`

## 10. Pruebas automatizadas

Ejecutar:

```powershell
python -m pytest -v
```

Las pruebas cubren el procesamiento de datos, las restricciones del optimizador y los endpoints de la API.

## 11. Consideraciones

La optimización utiliza rendimientos históricos para estimar el rendimiento esperado y el riesgo. Los resultados dependen de la calidad y representatividad de los datos proporcionados.

El modelo no garantiza rendimientos futuros ni elimina el riesgo de mercado.

La solución está diseñada como un servicio REST independiente, que puede integrarse con otras aplicaciones mediante solicitudes HTTP y respuestas JSON.