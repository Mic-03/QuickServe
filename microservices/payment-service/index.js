const express = require('express');
const mysql = require('mysql2/promise');
const midtransClient = require('midtrans-client');
const cors = require('cors');
const morgan = require('morgan');

const app = express();
app.use(cors());
app.use(morgan('dev'));
app.use(express.json());

// MySQL pool
const pool = mysql.createPool({
  host:     process.env.DB_HOST     || 'localhost',
  port:     process.env.DB_PORT     || 3306,
  user:     process.env.DB_USER     || 'root',
  password: process.env.DB_PASS     || 'root123',
  database: process.env.DB_NAME     || 'payment_db',
  waitForConnections: true,
});

// Auto-create table
async function init() {
  await pool.execute(`
    CREATE TABLE IF NOT EXISTS payments (
      id INT AUTO_INCREMENT PRIMARY KEY,
      order_id INT NOT NULL,
      user_id  INT NOT NULL,
      amount   DECIMAL(15,2) NOT NULL,
      status   VARCHAR(50) DEFAULT 'pending',
      token    TEXT,
      redirect_url TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);
  console.log('Payment table ready');
}

// Midtrans Snap client
const snap = new midtransClient.Snap({
  isProduction: false,
  serverKey: process.env.MIDTRANS_SERVER_KEY || 'your-server-key',
  clientKey: process.env.MIDTRANS_CLIENT_KEY || 'your-client-key',
});

// GET all payments
app.get('/api/payments', async (req, res) => {
  const [rows] = await pool.execute('SELECT * FROM payments');
  res.json(rows);
});

// GET payment by ID
app.get('/api/payments/:id', async (req, res) => {
  const [rows] = await pool.execute('SELECT * FROM payments WHERE id = ?', [req.params.id]);
  if (!rows.length) return res.status(404).json({ error: 'Not found' });
  res.json(rows[0]);
});

// POST create payment + get Midtrans token
app.post('/api/payments', async (req, res) => {
  const { order_id, user_id, amount } = req.body;

  const param = {
    transaction_details: {
      order_id: `ORDER-${order_id}-${Date.now()}`,
      gross_amount: amount,
    },
    customer_details: { customer_id: user_id.toString() },
  };

  try {
    const midtransRes = await snap.createTransaction(param);
    const [result] = await pool.execute(
      'INSERT INTO payments (order_id, user_id, amount, token, redirect_url) VALUES (?, ?, ?, ?, ?)',
      [order_id, user_id, amount, midtransRes.token, midtransRes.redirect_url]
    );
    res.status(201).json({
      id: result.insertId,
      token: midtransRes.token,
      redirect_url: midtransRes.redirect_url,
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: err.message });
  }
});

// PUT update payment status (Midtrans webhook)
app.put('/api/payments/:id', async (req, res) => {
  const { status } = req.body;
  await pool.execute('UPDATE payments SET status = ? WHERE id = ?', [status, req.params.id]);
  res.json({ message: 'Updated' });
});

app.get('/health', (req, res) => res.json({ status: 'Payment Service OK' }));

const PORT = 8084;
init().then(() => app.listen(PORT, () => console.log(`Payment Service on port ${PORT}`)));
