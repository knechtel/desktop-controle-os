from database import get_connection
from model.client import Client
from service.equipment_service import row_to_equipment


def _row_to_client(row):
    client = Client()
    client.id = row['id']
    client.name = row['name']
    client.cpf = row['cpf']
    client.email = row['email']
    client.endereco = row['address']
    client.telefone = row['phone']
    return client


def client_find_all():
    with get_connection() as conn:
        clients = [_row_to_client(r) for r in conn.execute('SELECT * FROM clients ORDER BY id')]
        by_id = {c.id: c for c in clients}
        for row in conn.execute('SELECT * FROM equipments ORDER BY id'):
            client = by_id.get(row['id_client'])
            if client is not None:
                client.list_equipments.append(row_to_equipment(row))
    return clients


def client_find_by_id(id):
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM clients WHERE id = ?', (int(id),)).fetchone()
        if row is None:
            return None
        client = _row_to_client(row)
        for e in conn.execute('SELECT * FROM equipments WHERE id_client = ? ORDER BY id', (client.id,)):
            client.list_equipments.append(row_to_equipment(e))
    return client


def client_update(client):
    with get_connection() as conn:
        conn.execute(
            'UPDATE clients SET name = ?, email = ?, cpf = ?, phone = ?, address = ? WHERE id = ?',
            (client.name, client.email, client.cpf, client.telefone, client.endereco, int(client.id)),
        )
    return True


def client_create(client):
    with get_connection() as conn:
        cur = conn.execute(
            'INSERT INTO clients (name, email, cpf, phone, address) VALUES (?, ?, ?, ?, ?)',
            (client.name, client.email, client.cpf, client.telefone, client.endereco),
        )
        return cur.lastrowid
