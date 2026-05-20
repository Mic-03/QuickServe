const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const morgan = require('morgan');
const cors = require('cors');

const app = express();
app.use(morgan('dev'));
app.use(cors());
app.use(express.json());

const USER_SERVICE_URL    = process.env.USER_SERVICE_URL    || 'http://localhost:8081';
const MENU_SERVICE_URL    = process.env.MENU_SERVICE_URL    || 'http://localhost:8082';
const ORDER_SERVICE_URL   = process.env.ORDER_SERVICE_URL   || 'http://localhost:8083';
const PAYMENT_SERVICE_URL = process.env.PAYMENT_SERVICE_URL || 'http://localhost:8084';

// Health check
app.get('/health', (req, res) => res.json({ status: 'Gateway OK' }));

// Route: /api/users  → user-service
app.use('/api/users', createProxyMiddleware({
  target: USER_SERVICE_URL,
  changeOrigin: true,
  pathRewrite: { '^/api/users': '/api/users' },
}));

// Route: /api/menus  → menu-service
app.use('/api/menus', createProxyMiddleware({
  target: MENU_SERVICE_URL,
  changeOrigin: true,
  pathRewrite: { '^/api/menus': '/api/menus' },
}));

// Route: /api/orders → order-service
app.use('/api/orders', createProxyMiddleware({
  target: ORDER_SERVICE_URL,
  changeOrigin: true,
  pathRewrite: { '^/api/orders': '/api/orders' },
}));

// Route: /api/payments → payment-service
app.use('/api/payments', createProxyMiddleware({
  target: PAYMENT_SERVICE_URL,
  changeOrigin: true,
  pathRewrite: { '^/api/payments': '/api/payments' },
}));

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`API Gateway running on port ${PORT}`));
