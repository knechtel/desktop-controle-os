from database import get_connection, now_millis
from model.equipment import Equipment


def _to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def row_to_equipment(row):
    equipment = Equipment()
    equipment.id = row['id']
    equipment.id_client = row['id_client']
    equipment.brand = row['brand']
    equipment.model = row['model']
    equipment.serial = row['serial']
    equipment.defectForRepair = row['defect_for_repair']
    equipment.price = row['price']
    equipment.obs = row['obs']
    equipment.description = row['description']
    equipment.autorizado = bool(row['autorizado'])
    equipment.devolucao = bool(row['devolucao'])
    equipment.pronto = bool(row['pronto'])
    equipment.entregue = bool(row['entregue'])
    equipment.garantia = bool(row['garantia'])
    equipment.departuretWarranty = bool(row['departure_warranty'])
    equipment.entryDate = row['entry_date']
    equipment.departureDate = row['departure_date']
    equipment.entryEquipmentWarranty = row['entry_equipment_warranty']
    equipment.departureEquipmentWarranty = row['departure_equipment_warranty']
    return equipment


def _row_to_dict(row):
    """Mesmo formato de resposta que a API remota devolvia."""
    return {
        'id': row['id'],
        'idClient': row['id_client'],
        'brand': row['brand'],
        'model': row['model'],
        'serial': row['serial'],
        'defectForRepair': row['defect_for_repair'],
        'price': row['price'],
        'obs': row['obs'],
        'description': row['description'],
        'autorizado': bool(row['autorizado']),
        'devolucao': bool(row['devolucao']),
        'pronto': bool(row['pronto']),
        'entregue': bool(row['entregue']),
        'garantia': bool(row['garantia']),
        'departuretWarranty': bool(row['departure_warranty']),
        'entryDate': row['entry_date'],
        'entryData': row['entry_date'],  # chave usada pelo main.py após update
        'departureDate': row['departure_date'],
        'entryEquipmentWarranty': row['entry_equipment_warranty'],
        'departureEquipmentWarranty': row['departure_equipment_warranty'],
    }


def equipment_find_by_id(id):
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM equipments WHERE id = ?', (int(id),)).fetchone()
    return _row_to_dict(row) if row else None


def equipment_update(equipment):
    with get_connection() as conn:
        current = conn.execute('SELECT * FROM equipments WHERE id = ?', (int(equipment.id),)).fetchone()
        if current is None:
            return {}

        now = now_millis()
        departure_date = current['departure_date']
        if equipment.entregue and departure_date is None:
            departure_date = now

        entry_warranty = current['entry_equipment_warranty']
        if equipment.garantia and entry_warranty is None:
            entry_warranty = now

        departure_warranty_date = current['departure_equipment_warranty']
        if equipment.garantia and equipment.departuretWarranty and departure_warranty_date is None:
            departure_warranty_date = now

        conn.execute(
            """UPDATE equipments SET
                brand = ?, model = ?, serial = ?, defect_for_repair = ?, price = ?, obs = ?,
                description = ?, autorizado = ?, devolucao = ?, pronto = ?, entregue = ?,
                garantia = ?, departure_warranty = ?, departure_date = ?,
                entry_equipment_warranty = ?, departure_equipment_warranty = ?
               WHERE id = ?""",
            (
                equipment.brand, equipment.model, equipment.serial, equipment.defectForRepair,
                _to_float(equipment.price), equipment.obs, equipment.description,
                int(bool(equipment.autorizado)), int(bool(equipment.devolucao)),
                int(bool(equipment.pronto)), int(bool(equipment.entregue)),
                int(bool(equipment.garantia)), int(bool(equipment.departuretWarranty)),
                departure_date, entry_warranty, departure_warranty_date,
                int(equipment.id),
            ),
        )
        row = conn.execute('SELECT * FROM equipments WHERE id = ?', (int(equipment.id),)).fetchone()
    return _row_to_dict(row)


def equipment_create(equipment):
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO equipments
                (id_client, brand, model, serial, defect_for_repair, price, obs, description,
                 autorizado, devolucao, pronto, entregue, entry_date)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                int(equipment.id_client), equipment.brand, equipment.model, equipment.serial,
                equipment.defectForRepair, _to_float(equipment.price), equipment.obs,
                equipment.description, int(bool(equipment.autorizado)),
                int(bool(equipment.devolucao)), int(bool(equipment.pronto)),
                int(bool(equipment.entregue)), now_millis(),
            ),
        )
        row = conn.execute('SELECT * FROM equipments WHERE id = ?', (cur.lastrowid,)).fetchone()
    return _row_to_dict(row)
