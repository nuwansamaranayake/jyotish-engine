# Troubleshooting Guide

Common issues and how to fix them. If your problem isn't listed here, [open a GitHub issue](https://github.com/nuwansamaranayake/jyotish-engine/issues).

---

## Installation Issues

### "Docker is not running"

**Symptom:** `docker-compose up` fails with "Cannot connect to the Docker daemon."

**Fix:** Open Docker Desktop and wait until it shows "Docker Desktop is running" (green icon in the system tray). Then try again.

### "Port already in use"

**Symptom:** Error message like `bind: address already in use` for port 4200 or 4201.

**Fix:** Something else is using that port. Either:
1. Stop the other program using that port, or
2. Change the port in `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "5200:8000"    # Changed from 4200 to 5200
  frontend:
    ports:
      - "5201:5173"    # Changed from 4201 to 5201
    environment:
      VITE_API_URL: http://localhost:5200   # Must match backend port
```

Then restart: `docker-compose down && docker-compose up --build`

### "Port forbidden" (Windows Hyper-V)

**Symptom:** `An attempt was made to access a socket in a way forbidden by its access permissions`

**Cause:** Windows Hyper-V reserves certain port ranges. Ports 3990-4189 are commonly reserved.

**Fix:** Use ports outside the reserved range (4200+ usually works). Check reserved ranges:
```cmd
netsh interface ipv4 show excludedportrange protocol=tcp
```

### Build fails on first run

**Symptom:** Docker build fails downloading packages.

**Fix:** Check your internet connection, then try:
```bash
docker-compose build --no-cache
docker-compose up
```

---

## Runtime Issues

### "Error loading chart: Network Error"

**Symptom:** The web UI shows "Network Error" when you click Calculate or try to display charts.

**Possible causes and fixes:**

1. **Backend not running.** Check: `docker ps` — look for `jyotish-engine-api` with status "healthy."

2. **Wrong port in frontend config.** Open `docker-compose.yml` and verify `VITE_API_URL` matches the backend port:
   ```yaml
   frontend:
     environment:
       VITE_API_URL: http://localhost:4200   # Must match backend port above
   ```

3. **Backend still starting.** The backend takes 10-20 seconds to initialize. Wait for the health check to show "healthy":
   ```bash
   docker ps
   ```

### Backend keeps restarting

**Symptom:** `docker ps` shows the backend container with status "Restarting."

**Fix:** Check the logs:
```bash
docker logs jyotish-engine-api
```

Look for `ImportError` or `ModuleNotFoundError`. If you see one, it usually means a code change broke an import. Check the error message for which file and module.

### "Method Not Allowed" on some endpoints

**Symptom:** You get `{"detail":"Method Not Allowed"}` when calling an endpoint.

**Cause:** You're using the wrong HTTP method. Most endpoints are `POST`, not `GET`.

**Fix:** Use `POST` with a JSON body:
```bash
# Wrong:
curl http://localhost:4200/api/v1/charts/generate

# Right:
curl -X POST http://localhost:4200/api/v1/charts/generate \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","birth_datetime":"1990-06-15T14:30:00","latitude":28.6139,"longitude":77.2090,"timezone":"Asia/Kolkata"}'
```

### "Field required" validation error

**Symptom:**
```json
{"detail":[{"type":"missing","loc":["body","birth_data"],"msg":"Field required"}]}
```

**Cause:** Some endpoints expect birth data nested under a `birth_data` key, others expect it flat.

**Fix:** Try wrapping your data:
```json
{
  "birth_data": {
    "name": "Test",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
  }
}
```

If that doesn't work, try flat (without the `birth_data` wrapper). The Swagger UI at `/docs` shows the exact format for each endpoint.

### Calculation returns unexpected results

**Possible causes:**

1. **Wrong timezone.** This is the #1 cause of incorrect charts. `Asia/Kolkata` (UTC+5:30) is very different from `Asia/Colombo` (UTC+5:30 but different historically). Always use the correct IANA timezone for the birth location.

2. **UTC vs local time.** The `birth_datetime` field should be in **local time** at the place of birth, NOT UTC. The engine converts to UTC internally using the timezone you provide.

3. **Ayanamsa difference.** If your chart doesn't match another software, check which ayanamsa the other software uses. Try adding `"ayanamsa_type": "RAMAN"` or `"ayanamsa_type": "KP"` to your request.

---

## Web Interface Issues

### Page shows blank / white screen

**Fix:** Open browser developer tools (F12) and check the Console tab for errors. Common causes:
- Frontend not connected to backend (check `VITE_API_URL`)
- JavaScript error from a missing component

### Location search not working

**Cause:** The location search uses an external geocoding service that requires internet access.

**Workaround:** Enter latitude, longitude, and timezone manually. Use Google Maps to find coordinates (right-click on a location → "What's here?").

---

## Docker Commands Cheat Sheet

| What You Want | Command |
|---------------|---------|
| Start everything | `docker-compose up` |
| Start in background | `docker-compose up -d` |
| Stop everything | `docker-compose down` |
| Rebuild after code changes | `docker-compose up --build` |
| View backend logs | `docker logs jyotish-engine-api` |
| View frontend logs | `docker logs jyotish-engine-ui` |
| Check container status | `docker ps` |
| Restart backend only | `docker-compose restart backend` |
| Restart frontend only | `docker-compose restart frontend` |
| Full clean rebuild | `docker-compose down && docker-compose up --build` |
| Remove all data and rebuild | `docker-compose down -v && docker-compose up --build` |

---

## Getting Help

1. **Check the logs** first: `docker logs jyotish-engine-api`
2. **Try the Swagger UI** at [http://localhost:4200/docs](http://localhost:4200/docs)
3. **Search existing issues** on [GitHub](https://github.com/nuwansamaranayake/jyotish-engine/issues)
4. **Open a new issue** with:
   - What you tried to do
   - The error message (copy/paste, not screenshot)
   - Your operating system (Windows/Mac/Linux)
   - Output of `docker ps` and `docker logs jyotish-engine-api`
