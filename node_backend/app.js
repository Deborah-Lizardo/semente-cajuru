const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const QRCode = require('qrcode');
const pool = require('./db');

const app = express();
app.use(cors());
app.use(bodyParser.json());

// Rota para gerar QR Code
app.get('/qr_code/:usuarioId', async (req, res) => {
    const { usuarioId } = req.params;
    const data = `PONTO:${usuarioId}`;
    try {
        const qrCodeDataURL = await QRCode.toDataURL(data);
        res.json({ qrCode: qrCodeDataURL });
    } catch (err) {
        res.status(500).json({ error: 'Erro ao gerar QR Code' });
    }
});

// Rota para registrar ponto (entrada/saída)
app.post('/registrar', async (req, res) => {
    const { usuarioId, tipo } = req.body;

    if (!usuarioId || !tipo) {
        return res.status(400).json({ error: 'usuarioId e tipo são obrigatórios' });
    }

    try {
        // Checar último registro
        const [ultimo] = await pool.query(
            'SELECT * FROM registro_ponto WHERE usuario_id = ? ORDER BY data_hora DESC LIMIT 1',
            [usuarioId]
        );

        const last = ultimo[0];
        if (tipo === 'entrada' && last?.tipo === 'entrada') {
            return res.status(400).json({ error: 'Já registrou entrada!' });
        }
        if (tipo === 'saida' && (!last || last.tipo !== 'entrada')) {
            return res.status(400).json({ error: 'Não pode registrar saída sem entrada!' });
        }

        await pool.query('INSERT INTO registro_ponto (usuario_id, tipo) VALUES (?, ?)', [usuarioId, tipo]);
        res.json({ success: `${tipo.toUpperCase()} registrada!` });
    } catch (err) {
        console.log(err);
        res.status(500).json({ error: 'Erro ao registrar ponto' });
    }
});

// Rota para histórico
app.get('/historico/:usuarioId', async (req, res) => {
    const { usuarioId } = req.params;
    try {
        // Verificar tipo do usuário
        const [usuarios] = await pool.query('SELECT tipo FROM usuario WHERE id = ?', [usuarioId]);
        const tipo = usuarios[0].tipo;

        let registros;
        if (tipo === 'admin') {
            [registros] = await pool.query(
                'SELECT rp.*, u.nome, u.email FROM registro_ponto rp JOIN usuario u ON rp.usuario_id = u.id ORDER BY rp.data_hora DESC'
            );
        } else {
            [registros] = await pool.query(
                'SELECT * FROM registro_ponto WHERE usuario_id = ? ORDER BY data_hora DESC',
                [usuarioId]
            );
        }

        res.json({ registros });
    } catch (err) {
        console.log(err);
        res.status(500).json({ error: 'Erro ao buscar histórico' });
    }
});

app.listen(3001, () => console.log('Node backend rodando na porta 3001'));
