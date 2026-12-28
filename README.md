# FinTec Mayor

Aplicación web para explorar productos financieros, conversar con un asistente y gestionar solicitudes y contratos.

## Tecnologías

- **Frontend:** Next.js, React, TypeScript, Tailwind CSS, Zustand y Axios.
- **Backend:** FastAPI, SQLAlchemy y PostgreSQL.

## Requisitos

- Python 3.12
- Node.js 20 o superior y npm
- PostgreSQL

## Configuración

1. Configura el backend:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Edita `backend/.env`: configura `DATABASE_URL` para tu instancia de PostgreSQL y reemplaza `SECRET_KEY` por un valor aleatorio de al menos 32 caracteres. Puedes generar uno con:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

3. Inicializa la base de datos y arranca la API desde `backend`:

   ```powershell
   python -m app.init_db
   uvicorn app.main:app --reload
   ```

   La documentación interactiva está disponible en `http://localhost:8000/docs`.

4. En otra terminal, configura y ejecuta el frontend:

   ```powershell
   cd frontend
   Copy-Item .env.example .env.local
   npm install
   npm run dev
   ```

   Abre `http://localhost:3000`. `NEXT_PUBLIC_API_URL` puede apuntar a otra URL de la API; en ese caso, configura `FRONTEND_ORIGIN` en el entorno del backend con el origen del frontend.

## Funciones disponibles

- Registro e inicio de sesión con JWT.
- Panel de inicio e historial de productos del usuario.
- Chat para solicitudes de crédito, inversiones y seguros.
- Firma electrónica simple en el navegador y descarga del contrato PDF.

Los contratos y firmas se generan localmente en `backend/contracts/` y no se versionan. Los archivos `.env`, respaldos de base de datos, dependencias instaladas y artefactos de compilación también se excluyen de Git. No subas credenciales reales; si alguna ya se compartió, rótala.
