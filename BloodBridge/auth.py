from database import get_connection, hash_password


def register_donor(data):
    if len(data) != 10:
        raise ValueError('Donor registration expects 10 fields.')
    name, age, gender, phone, email, blood_group, city, address, password, share_contact = data
    password_hash = hash_password(password)
    with get_connection() as con:
        con.execute('''INSERT INTO Donors
            (name, age, gender, phone, email, blood_group, city, address, password_hash, share_contact)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (name, int(age), gender, phone, email, blood_group, city, address,
             password_hash, int(share_contact)))


def login_donor(email, password):
    with get_connection() as con:
        return con.execute('''SELECT donor_id, name, email FROM Donors
            WHERE lower(email)=lower(?) AND password_hash=? AND active=1''',
            (email, hash_password(password))).fetchone()


def login_admin(email, password):
    with get_connection() as con:
        return con.execute('''SELECT admin_id, name, email FROM Admin
            WHERE lower(email)=lower(?) AND password_hash=?''',
            (email, hash_password(password))).fetchone()
