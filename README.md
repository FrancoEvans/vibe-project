# vibe-project

# 🚀 Social Scheduler - MVP

Un sistema completo para programar tweets automáticamente. Backend en Python + FastAPI, Frontend en React.

## 📁 Estructura del Proyecto

```
social-scheduler/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── scheduler.py
│   ├── twitter_service.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── Login.jsx
    │   │   ├── Navbar.jsx
    │   │   ├── Dashboard.jsx
    │   │   ├── PostComposer.jsx
    │   │   └── PostList.jsx
    │   ├── App.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── postcss.config.js
```

## 🛠️ Instalación

### Backend (Python)

```bash
# Crear carpeta del proyecto
mkdir social-scheduler
cd social-scheduler
mkdir backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Mac/Linux:
source venv/bin/activate

# Instalar dependencias
cd backend
pip install -r requirements.txt

# Ejecutar el servidor
python main.py
```

El backend estará corriendo en `http://localhost:8000`

### Frontend (React)

```bash
# En otra terminal, desde la carpeta raíz
cd social-scheduler
mkdir frontend
cd frontend

# Copiar todos los archivos del frontend
# (package.json, vite.config.js, etc.)

# Instalar dependencias
npm install

# Crear postcss.config.js
echo "export default { plugins: { tailwindcss: {}, autoprefixer: {} } }" > postcss.config.js

# Ejecutar el frontend
npm run dev
```

El frontend estará corriendo en `http://localhost:5173`

## 📝 Cómo Usar

1. **Abre el navegador** en `http://localhost:5173`

2. **Login**: 
   - Usuario: `@tuusuario` (cualquier nombre)
   - Token: `token123` (cualquier texto)
   - Secret: `secret123` (cualquier texto)
   
   ⚠️ Este es un MVP simulado. En producción usarías OAuth real de Twitter.

3. **Crear un Tweet**:
   - Escribe tu tweet (máximo 280 caracteres)
   - Selecciona fecha y hora
   - Click en "Programar Tweet"

4. **Ver Tweets Programados**:
   - Lista en tiempo real de tus tweets
   - Puedes publicar inmediatamente
   - Puedes eliminar tweets pendientes

5. **Publicación Automática**:
   - El scheduler revisa cada minuto
   - Publica automáticamente cuando llega la hora

## 🔥 Features

✅ Login simulado (OAuth en producción)  
✅ Crear tweets con contador de caracteres  
✅ Preview del tweet  
✅ Programar fecha y hora  
✅ Lista de tweets programados  
✅ Publicación automática  
✅ Publicar inmediatamente  
✅ Eliminar tweets pendientes  
✅ Estados: Pendiente, Publicado, Fallido  

## 🚀 Próximos Pasos para Producción

### 1. OAuth Real de Twitter

```python
# Registrar app en: https://developer.twitter.com/
# Obtener: API Key, API Secret, Bearer Token

# Instalar tweepy
pip install tweepy

# En twitter_service.py:
import tweepy

def publish_tweet(self, user, content):
    auth = tweepy.OAuthHandler(CONSUMER_KEY, CONSUMER_SECRET)
    auth.set_access_token(user.twitter_token, user.twitter_secret)
    api = tweepy.API(auth)
    api.update_status(content)
```

### 2. Migrar a PostgreSQL

```python
# En database.py:
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/scheduler"
```

### 3. Deploy

**Backend:**
- Railway.app
- Render.com
- PythonAnywhere

**Frontend:**
- Vercel (gratis)
- Netlify (gratis)

### 4. Agregar Stripe para Cobrar

```bash
pip install stripe
```

```python
# Crear planes:
# - Free: 5 tweets/mes
# - Pro: $20/mes - 100 tweets/mes
# - Business: $50/mes - ilimitado
```

## 💰 Monetización

1. **Freemium**: 5 tweets gratis, después pagar
2. **$20/mes**: 100 tweets programados
3. **$50/mes**: Tweets ilimitados + analytics
4. **$100/mes**: White label para agencias

## 🐛 Troubleshooting

**Error: "Connection refused"**
- Verifica que el backend esté corriendo en puerto 8000
- Verifica que el frontend esté corriendo en puerto 5173

**Error: "Token inválido"**
- Cierra sesión y vuelve a iniciar sesión

**Los tweets no se publican automáticamente**
- Verifica que el scheduler esté corriendo (mensaje en consola del backend)
- Verifica que la hora programada sea futura

## 📧 Contacto

Hecho con 💙 por tu nombre

---

**⚠️ IMPORTANTE**: Este es un MVP para aprender y testear. Para producción necesitas:
- OAuth real de Twitter
- Base de datos en producción (PostgreSQL)
- Variables de entorno seguras
- Rate limiting
- Tests
- Monitoreo