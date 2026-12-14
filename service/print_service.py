import html
import os
import tempfile
import webbrowser
from datetime import datetime

from service.client_service import client_find_by_id


def _fmt_date(millis):
    if millis is None:
        return ''
    return datetime.fromtimestamp(millis / 1000).strftime('%d/%m/%Y')


def _yes_no(value):
    return 'Sim' if value else 'Não'


def print_os(client_id):
    """Gera a OS em HTML a partir do banco local e abre no navegador para impressão."""
    client = client_find_by_id(client_id)
    if client is None:
        return False

    e = lambda v: html.escape('' if v is None else str(v))
    rows = ''
    for eq in client.list_equipments:
        rows += f"""
        <h3>Equipamento #{eq.id}</h3>
        <table>
          <tr><th>Descrição</th><td>{e(eq.description)}</td><th>Marca</th><td>{e(eq.brand)}</td></tr>
          <tr><th>Modelo</th><td>{e(eq.model)}</td><th>Série</th><td>{e(eq.serial)}</td></tr>
          <tr><th>Defeito</th><td colspan="3">{e(eq.defectForRepair)}</td></tr>
          <tr><th>Preço</th><td>R$ {e(eq.price)}</td><th>Autorizado</th><td>{_yes_no(eq.autorizado)}</td></tr>
          <tr><th>Entrada</th><td>{_fmt_date(eq.entryDate)}</td><th>Saída</th><td>{_fmt_date(eq.departureDate)}</td></tr>
          <tr><th>Garantia</th><td>{_yes_no(eq.garantia)}</td><th>Entrada garantia</th><td>{_fmt_date(eq.entryEquipmentWarranty)}</td></tr>
          <tr><th>Observações</th><td colspan="3">{e(eq.obs)}</td></tr>
        </table>"""

    page = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>OS {client.id}</title>
<style>
  body {{ font-family: sans-serif; margin: 2rem; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 1rem; }}
  th, td {{ border: 1px solid #999; padding: 6px; text-align: left; }}
  th {{ background: #eee; width: 15%; }}
</style></head>
<body onload="window.print()">
  <h1>Ordem de Serviço Nº {client.id}</h1>
  <table>
    <tr><th>Cliente</th><td>{e(client.name)}</td><th>CPF</th><td>{e(client.cpf)}</td></tr>
    <tr><th>Telefone</th><td>{e(client.telefone)}</td><th>Email</th><td>{e(client.email)}</td></tr>
    <tr><th>Endereço</th><td colspan="3">{e(client.endereco)}</td></tr>
  </table>
  {rows}
</body></html>"""

    path = os.path.join(tempfile.gettempdir(), f'os_{client.id}.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(page)
    webbrowser.open('file://' + path)
    return True
