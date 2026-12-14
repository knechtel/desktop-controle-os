from database import get_connection, hash_password


def user_find(login, password):
    with get_connection() as conn:
        row = conn.execute(
            'SELECT id, login FROM users WHERE login = ? AND password = ?',
            (login, hash_password(password)),
        ).fetchone()
    return dict(row) if row else None
