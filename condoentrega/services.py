from .db import conectar

def cadastrar(caminho, apartamento, destinatario, rastreio, usuario):
    apartamento = apartamento.strip()
    destinatario = destinatario.strip()
    rastreio = rastreio.strip()
    if not apartamento or not destinatario or len(destinatario) > 120 or len(rastreio) > 80:
        raise ValueError("Informe o apartamento e o destinatário (até 120 caracteres). O rastreio aceita até 80.")
    with conectar(caminho) as conn:
        apt = conn.execute("SELECT id FROM apartamento WHERE numero=?", (apartamento,)).fetchone()
        if apt is None:
            raise ValueError("Selecione um apartamento cadastrado.")
        cursor = conn.execute(
            "INSERT INTO encomenda(apartamento_id,destinatario,rastreio,recebido_por) VALUES(?,?,?,?)",
            (apt["id"], destinatario, rastreio or None, usuario))
        return cursor.lastrowid

def consultar(caminho, apartamento="", status=""):
    if status not in ("", "Pendente", "Retirada"):
        raise ValueError("Situação inválida.")
    with conectar(caminho) as conn:
        return conn.execute("""
            SELECT e.*, a.numero, u.login AS funcionario
            FROM encomenda e JOIN apartamento a ON a.id=e.apartamento_id
            JOIN usuario u ON u.id=e.recebido_por
            WHERE (?='' OR a.numero=?) AND (?='' OR e.status=?)
            ORDER BY e.id DESC LIMIT 200
        """, (apartamento, apartamento, status, status)).fetchall()

def retirar(caminho, id_encomenda, usuario):
    with conectar(caminho) as conn:
        cursor = conn.execute("""
            UPDATE encomenda SET status='Retirada', retirado_em=CURRENT_TIMESTAMP, retirado_por=?
            WHERE id=? AND status='Pendente'
        """, (usuario,id_encomenda))
        return cursor.rowcount == 1


def resumir(caminho, apartamento=""):
    """Contabiliza todos os registros do apartamento, sem o limite da listagem."""
    with conectar(caminho) as conn:
        linha = conn.execute("""
            SELECT COUNT(*) AS total,
                   COUNT(CASE WHEN e.status='Pendente' THEN 1 END) AS pendentes,
                   COUNT(CASE WHEN e.status='Retirada' THEN 1 END) AS retiradas
            FROM encomenda e JOIN apartamento a ON a.id=e.apartamento_id
            WHERE (?='' OR a.numero=?)
        """, (apartamento, apartamento)).fetchone()
        return dict(linha)
