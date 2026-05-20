<template>
  <div class="home">
    <h2>Selamat datang di Food App!</h2>
    <p>Microservices architecture dengan Docker</p>
    <div class="services">
      <div v-for="s in services" :key="s.name" class="card">
        <h3>{{ s.name }}</h3>
        <p>{{ s.tech }}</p>
        <p class="port">Port: {{ s.port }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
const services = [
  { name: 'User Service',    tech: 'Spring Boot + MySQL', port: 8081 },
  { name: 'Menu Service',    tech: 'FastAPI + MongoDB',   port: 8082 },
  { name: 'Order Service',   tech: 'Go + MySQL',          port: 8083 },
  { name: 'Payment Service', tech: 'Express + Midtrans',  port: 8084 },
]
</script>

<style scoped>
.home { text-align: center; padding: 2rem; }
h2 { font-size: 2rem; margin-bottom: 0.5rem; }
.services { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 2rem; }
.card { background: white; border-radius: 8px; padding: 1.5rem; box-shadow: 0 2px 8px rgba(0,0,0,.1); }
.card h3 { color: #e74c3c; margin-bottom: 0.5rem; }
.port { color: #666; font-size: 0.85rem; margin-top: 0.5rem; }
</style>
