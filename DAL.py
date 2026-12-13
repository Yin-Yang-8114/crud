import mysql.connector as sql



def create_db():
    connection = sql.connect(
    host = "localhost",
    port = 3306,
    user = "root",
    password = "root")
    try:
        cursor = connection.cursor()
        cursor.execute("""CREATE DATABASE IF NOT EXISTS support_tickets_db
    DEFAULT  CHARACTER SET = 'utf8mb4';
        """)
    finally:
        cursor.close()
        connection.close()

def get_connection():
    connection = sql.connect(
    host = "localhost",
    port = 3306,
    user = "root",
    password = "root",
    database = "support_tickets_db")
    return connection 



def create_table():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS tickets(  
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_name VARCHAR(100),
        title VARCHAR(150),
        description TEXT,
        priority VARCHAR(10),
        status VARCHAR(20)
        );""")
    finally:
        cursor.close()
        connection.close()



def fetch_query(query:str,params:tuple=(),fetch_all=True):
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True,buffered=True)
        cursor.execute(query,params)
        if fetch_all:
            return cursor.fetchall()
        else:
            return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

def execute_query(query:str,params:tuple=(),return_last_rowid=True):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(query,params)
        connection.commit()
        if return_last_rowid:
            return cursor.lastrowid
        else:
            return cursor.rowcount
    finally:
        cursor.close()
        connection.close()



def insert_ticket(ticket):
    status =  "OPEN"
    ticket_id = execute_query("""INSERT INTO `tickets`(`title`,`priority`,`description`,`status`,`customer_name`) VALUES(%s,%s,%s,%s,%s);
    """,(ticket.title,ticket.priority,ticket.description,status,ticket.customer_name))
    return {
        "id": ticket_id,
        "customer_name": ticket.customer_name,
        "title": ticket.title,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": status}


def select_tickets(priority,status):
    query= "SELECT * FROM tickets WHERE 1=1"
    params = []
    if priority:
        query+= " AND priority =%s"
        params.append(priority)
    if status:
        query += " AND status = %s"
        params.append(status)
    return fetch_query(query,tuple(params))


def select_ticket(ticket_id):
    return fetch_query("SELECT * FROM tickets WHERE id = %s",(ticket_id,),False)

def patch_ticket(status,ticket_id):
    return execute_query("UPDATE tickets SET status = %s WHERE id = %s",(status,ticket_id),False)


def select_summary():
    dict1 = {}
    dict1 |= fetch_query("SELECT COUNT(*) AS total FROM tickets", (), False)
    dict1 |= fetch_query("SELECT COUNT(*) AS open FROM tickets WHERE status = %s", ("OPEN",), False)
    dict1 |= fetch_query("SELECT COUNT(*) AS in_progress FROM tickets WHERE status = %s", ("IN_PROGRESS",), False)
    dict1 |= fetch_query("SELECT COUNT(*) AS closed FROM tickets WHERE status = %s", ("CLOSED",), False)
    dict1 |= fetch_query(
        "SELECT COUNT(*) AS high_priority_active FROM tickets WHERE priority = %s AND status IN (%s, %s)",
        ("HIGH", "OPEN", "IN_PROGRESS"),
        False
    )
    return dict1