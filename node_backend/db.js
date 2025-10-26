const mysql = require('mysql2/promise');

const pool = mysql.createPool({
    host: 'localhost',
    user: 'root',
    password: '***REMOVIDO***',
    database: 'controle_ponto',
    waitForConnections: true,
    connectionLimit: 10
});

module.exports = pool;
