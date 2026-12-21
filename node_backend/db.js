const path = require('path');
const mysql = require('mysql2/promise');

// Usa o mesmo .env da raiz do projeto (o mesmo que o Flask lê)
require('dotenv').config({ path: path.join(__dirname, '..', '.env'), quiet: true });

const pool = mysql.createPool({
    host: process.env.DB_HOST || 'localhost',
    port: Number(process.env.DB_PORT || 3306),
    user: process.env.DB_USER || 'semente_app',
    password: process.env.DB_PASSWORD || '',
    database: process.env.DB_NAME || 'controle_ponto',
    waitForConnections: true,
    connectionLimit: 10
});

module.exports = pool;
