<template>
  <div>
    <h2>Menu</h2>
    <div v-if="loading">Loading...</div>
    <div v-else class="grid">
      <div v-for="item in menus" :key="item.id" class="card">
        <h3>{{ item.name }}</h3>
        <p>{{ item.description }}</p>
        <p class="price">Rp {{ item.price.toLocaleString('id-ID') }}</p>
        <button @click="order(item)">Pesan</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const menus = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await axios.get('/api/menus')
    menus.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function order(item) {
  alert(`Memesan: ${item.name}`)
}
</script>

<style scoped>
h2 { margin-bottom: 1rem; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 1rem; }
.card { background: white; border-radius: 8px; padding: 1.5rem; box-shadow: 0 2px 8px rgba(0,0,0,.1); }
.price { color: #e74c3c; font-weight: bold; margin: 0.5rem 0; }
button { background: #e74c3c; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer; }
</style>
