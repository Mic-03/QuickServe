# 🐳 Microservices Food App — Docker Deployment Guide

## Arsitektur
```
Client (Vue.js) → API Gateway (Express) → User Service    (Spring Boot) → MySQL
                                        → Menu Service    (FastAPI)     → MongoDB
                                        → Order Service   (Go)          → MySQL
                                        → Payment Service (Express)     → MySQL
```

---

## 📁 Struktur Folder

```
microservices/
├── docker-compose.yml
├── Makefile
├── .env.example
├── api-gateway/
│   ├── index.js
│   ├── package.json
│   └── Dockerfile
├── user-service/           # Spring Boot
│   ├── pom.xml
│   ├── Dockerfile
│   └── src/
├── menu-service/           # FastAPI
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── order-service/          # Go
│   ├── main.go
│   ├── go.mod
│   └── Dockerfile
├── payment-service/        # Express + Midtrans
│   ├── index.js
│   ├── package.json
│   └── Dockerfile
└── client/                 # Vue.js
    ├── src/
    ├── nginx/
    ├── package.json
    └── Dockerfile
```

---

## 🚀 Step-by-Step Deploy ke Docker

### STEP 1 — Install Prerequisites

```bash
# Cek Docker sudah terinstall
docker --version        # Docker 20.x+
docker compose version  # Docker Compose v2.x+

# Kalau belum, install Docker Desktop dari:
# https://www.docker.com/products/docker-desktop/
```

### STEP 2 — Clone / Siapkan Project

```bash
# Masuk ke folder project
cd microservices/

# Copy file environment
cp .env.example .env

# Edit .env dan isi Midtrans key kamu
# Dapatkan key di: https://dashboard.sandbox.midtrans.com
nano .env
```

### STEP 3 — Build Semua Docker Image

```bash
# Build semua service sekaligus
docker compose build

# Atau build satu-satu (untuk debugging):
docker compose build user-service
docker compose build menu-service
docker compose build order-service
docker compose build payment-service
docker compose build api-gateway
docker compose build client
```

### STEP 4 — Jalankan Semua Container

```bash
# Start semua service (detached / background)
docker compose up -d

# Atau gunakan Makefile:
make up
```

### STEP 5 — Cek Status Container

```bash
docker compose ps
# Semua service harus STATUS: Up (healthy)

# Output yang diharapkan:
# NAME              STATUS           PORTS
# user-db           Up (healthy)     0.0.0.0:3307->3306/tcp
# order-db          Up (healthy)     0.0.0.0:3308->3306/tcp
# payment-db        Up (healthy)     0.0.0.0:3309->3306/tcp
# menu-db           Up               0.0.0.0:27017->27017/tcp
# user-service      Up               0.0.0.0:8081->8081/tcp
# menu-service      Up               0.0.0.0:8082->8082/tcp
# order-service     Up               0.0.0.0:8083->8083/tcp
# payment-service   Up               0.0.0.0:8084->8084/tcp
# api-gateway       Up               0.0.0.0:3000->3000/tcp
# client            Up               0.0.0.0:80->80/tcp
```

### STEP 6 — Verifikasi Setiap Service

```bash
# Health check semua endpoint:
curl http://localhost:3000/health    # API Gateway
curl http://localhost:8081/api/users # User Service
curl http://localhost:8082/api/menus # Menu Service
curl http://localhost:8083/api/orders # Order Service
curl http://localhost:8084/health    # Payment Service

# Buka browser:
# → Frontend:    http://localhost
# → API Gateway: http://localhost:3000
```

---

## 🧪 Test API via cURL

### User Service
```bash
# Buat user baru
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Budi","email":"budi@email.com","password":"pass123","phone":"081234567890"}'

# Get semua user
curl http://localhost:3000/api/users
```

### Menu Service
```bash
# Tambah menu
curl -X POST http://localhost:3000/api/menus \
  -H "Content-Type: application/json" \
  -d '{"name":"Nasi Goreng","description":"Nasi goreng spesial","price":25000,"category":"rice"}'

# Get semua menu
curl http://localhost:3000/api/menus
```

### Order Service
```bash
# Buat order
curl -X POST http://localhost:3000/api/orders \
  -H "Content-Type: application/json" \
  -d '{"user_id":1,"menu_id":1,"qty":2,"total":50000,"address":"Jl. Contoh No.1"}'
```

### Payment Service
```bash
# Buat pembayaran (akan return Midtrans token)
curl -X POST http://localhost:3000/api/payments \
  -H "Content-Type: application/json" \
  -d '{"order_id":1,"user_id":1,"amount":50000}'
```

---

## 📋 Port Mapping

| Service         | Port Internal | Port Host |
|-----------------|---------------|-----------|
| Client (Vue)    | 80            | 80        |
| API Gateway     | 3000          | 3000      |
| User Service    | 8081          | 8081      |
| Menu Service    | 8082          | 8082      |
| Order Service   | 8083          | 8083      |
| Payment Service | 8084          | 8084      |
| MySQL (user)    | 3306          | 3307      |
| MySQL (order)   | 3306          | 3308      |
| MySQL (payment) | 3306          | 3309      |
| MongoDB (menu)  | 27017         | 27017     |

---

## 🛑 Perintah Berguna

```bash
# Stop semua container
docker compose down

# Stop dan hapus semua volume (HATI-HATI: data hilang!)
docker compose down -v

# Lihat logs semua service
docker compose logs -f

# Lihat logs service tertentu
docker compose logs -f user-service
docker compose logs -f menu-service

# Restart service tertentu
docker compose restart payment-service

# Masuk ke dalam container
docker exec -it user-service bash
docker exec -it user-db mysql -u root -proot123 user_db

# Rebuild satu service setelah ada perubahan kode
docker compose up -d --build user-service
```

---

## 🐛 Troubleshooting

**Container langsung exit:**
```bash
docker compose logs <nama-service>
# Baca error message-nya
```

**Database connection refused:**
```bash
# Tunggu database healthy dulu
docker compose ps
# Pastikan DB status: healthy sebelum service lain jalan
```

**Port sudah terpakai:**
```bash
# Cek port yang dipakai
lsof -i :3000
# Ganti port di docker-compose.yml jika perlu
```

**User Service gagal build (Maven timeout):**
```bash
# Build ulang dengan cache
docker compose build --no-cache user-service
```

**Midtrans error:**
```bash
# Pastikan MIDTRANS_SERVER_KEY sudah diisi di .env
# Gunakan Sandbox key untuk testing (prefix: SB-)
```
