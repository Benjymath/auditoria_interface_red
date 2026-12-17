# 📋 INSTRUCCIONES: SUBIR A GITHUB

## 🚀 2 Pasos finales para publicar tu proyecto

### Paso 1: Crear Repositorio en GitHub

1. Abre: https://github.com/new
2. Completa:
   - **Repository name:** `auditoria_interface_red`
   - **Description:** "Automated network interface audit system for Cisco and Aruba switches"
   - **Public** o **Private** (tu elección)
   - **Desactiva:** "Initialize this repository with a README" (ya tiene uno)
3. Click en "Create repository"

---

### Paso 2: Conectar y Subir

Copia y pega **ESTO ENTERO** en PowerShell (en tu carpeta del proyecto):

```powershell
cd "C:\Users\Metrica\Documents\python\script - auditoria_interface_red"

git branch -M main
git remote add origin https://github.com/TU_USUARIO/auditoria_interface_red.git
git push -u origin main
```

**Reemplaza `TU_USUARIO` con tu username de GitHub**

Te pedirá autenticación (usa tu token de GitHub si tienes 2FA).

---

## ✅ ¡Listo!

Después de hacer push:
- Tu repositorio estará en: `https://github.com/TU_USUARIO/auditoria_interface_red`
- Los usuarios verán el README con instrucciones
- Los datos sensibles estarán protegidos por .gitignore

---

## 🔒 Seguridad Verificada

✅ `credenciales.yaml` - **NO se sube** (protegido por .gitignore)
✅ `switches.txt` - **NO se sube** (protegido por .gitignore)
✅ `*.xlsx` - **NO se sube** (protegido por .gitignore)
✅ `logs/` - **NO se sube** (protegido por .gitignore)

✓ `credenciales.example.yaml` - **SÍ se sube** (ejemplo con IPs 192.168.x.x)
✓ `switches.example.txt` - **SÍ se sube** (ejemplo con IPs 192.168.x.x)

---

## 📞 Problemas Comunes

### ❌ "fatal: 'origin' already exists"
```powershell
git remote remove origin
git remote add origin https://github.com/TU_USUARIO/auditoria_interface_red.git
```

### ❌ "Authentication failed"
Usa un **Personal Access Token** de GitHub:
1. Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Genera uno con permisos `repo`
3. Usa ese token como password

### ❌ "branch 'main' set up to track 'origin/main'"
Normal, significa que ya está conectado. Solo espera a que termine.

---

**¡Listo! Tu proyecto está en GitHub! 🎉**
