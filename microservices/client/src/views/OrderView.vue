<template>
  <div>
    <h2>Daftar Order</h2>
    <div v-if="loading">Loading...</div>
    <table v-else>
      <thead><tr><th>ID</th><th>User</th><th>Menu</th><th>Qty</th><th>Total</th><th>Status</th></tr></thead>
      <tbody>
        <tr v-for="o in orders" :key="o.ID">
          <td>{{ o.ID }}</td>
          <td>{{ o.user_id }}</td>
          <td>{{ o.menu_id }}</td>
          <td>{{ o.qty }}</td>
          <td>Rp {{ o.total?.toLocaleString('id-ID') }}</td>
          <td><span :class="'badge ' + o.status">{{ o.status }}</span></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const orders = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await axios.get('/api/orders')
    orders.value = res.data || []
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>

<style scoped>
h2 { margin-bottom: 1rem; }
table { width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; }
th, td { padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #eee; }
th { background: #e74c3c; color: white; }
.badge { padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; }
.pending { background: #ffeaa7; color: #fdcb6e; }
.paid { background: #55efc4; color: #00b894; }
</style>
