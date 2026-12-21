// API em Node.js para registrar ponto e consultar histórico.
// O QR Code fica no Flask (routes/attendance_routes.py); aqui ficam só as rotas de dados.
const express = require('express');
const cors = require('cors');
const pool = require('./db');

const app = express();
app.use(cors());
app.use(express.json());

// Registrar ponto (entrada/saída)
app.post('/registrar', async (req, res) => {
    const { usuarioId, tipo } = req.body || {};

    if (!usuarioId || !['entrada', 'saida'].includes(tipo)) {
        return res.status(400).json({ error: 'usuarioId e tipo (entrada ou saida) são obrigatórios' });
    }

    try {
        // Checar último registro
        const [ultimo] = await pool.query(
            'SELECT tipo FROM registro_ponto WHERE usuario_id = ? ORDER BY data_hora DESC, id DESC LIMIT 1',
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
        console.error(err);
        res.status(500).json({ error: 'Erro ao registrar ponto' });
    }
});

// Histórico: admin vê todos, voluntário só os próprios
app.get('/historico/:usuarioId', async (req, res) => {
    const { usuarioId } = req.params;
    try {
        const [usuarios] = await pool.query('SELECT tipo FROM usuario WHERE id = ?', [usuarioId]);
        if (usuarios.length === 0) {
            return res.status(404).json({ error: 'Usuário não encontrado' });
        }

        let registros;
        if (usuarios[0].tipo === 'admin') {
            [registros] = await pool.query(
                'SELECT rp.*, u.nome, u.email FROM registro_ponto rp JOIN usuario u ON rp.usuario_id = u.id ORDER BY rp.data_hora DESC, rp.id DESC'
            );
        } else {
            [registros] = await pool.query(
                'SELECT * FROM registro_ponto WHERE usuario_id = ? ORDER BY data_hora DESC, id DESC',
                [usuarioId]
            );
        }

        res.json({ registros });
    } catch (err) {
        console.error(err);
        res.status(500).json({ error: 'Erro ao buscar histórico' });
    }
});

const PORT = Number(process.env.NODE_PORT || 3001);
app.listen(PORT, () => console.log(`Node backend rodando na porta ${PORT}`));
