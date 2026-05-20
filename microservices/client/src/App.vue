<template>
  <div id="app">
    <nav class="navbar">
      <h1>🍜 Food App</h1>
      <router-link to="/">Home</router-link>
      <router-link to="/menu">Menu</router-link>
      <router-link to="/orders">Orders</router-link>
    </nav>
    <main>
      <router-view />
    </main>
  </div>
</template>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: sans-serif; background: #f5f5f5; }
.navbar { background: #e74c3c; padding: 1rem 2rem; display: flex; align-items: center; gap: 1.5rem; color: white; }
.navbar h1 { flex: 1; }
.navbar a { color: white; text-decoration: none; font-weight: bold; }
main { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
</style>
