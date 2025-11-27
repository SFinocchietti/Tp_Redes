import socket
import threading
import mysql.connector
import requests


#   funcion para crear la base de datos si no existe

def crear_base_si_no_existe():
    try:
        db_temp = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        cursor_temp = db_temp.cursor()
        cursor_temp.execute("CREATE DATABASE IF NOT EXISTS socketsTarea_tp")
        print("Base 'socketsTarea_tp' creada o ya existente.")
        db_temp.close()
    except mysql.connector.Error as err:
        print(f"Error creando base: {err}")



# Crear base antes de conectar
crear_base_si_no_existe()


#   tengo que tener xamp conectado y correr el servidor de mysql

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="socketsTarea_tp"
)

cursor = db.cursor()

# Crear tablas si no existen
cursor.execute("""
CREATE TABLE IF NOT EXISTS repositorios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(255),
    nombre_repo VARCHAR(255)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS followers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(255),
    follower VARCHAR(255)
)
""")

db.commit()


# función para obtener los repos de git

def obtener_repos(usuario):
    url = f"https://api.github.com/users/{usuario}/repos"
    data = requests.get(url).json()
    return [repo["name"] for repo in data]

# -----------------------------
# función para obtener followers de git
# -----------------------------
def obtener_followers(usuario):
    url = f"https://api.github.com/users/{usuario}/followers"
    data = requests.get(url).json()
    return [f["login"] for f in data]

# -----------------------------
# manejo de cada cliente
# -----------------------------
#conn es la conexion entre servidor y cliente
def manejar_cliente(conn, addr): 
    print(f"[+] Nuevo cliente conectado: {addr}") #ip y puerto

    # Recibe el usuario
    usuario = conn.recv(1024).decode()
    print(f"Usuario recibido: {usuario}")

    # Hace la consulta a git y guarda en la db
    repos = obtener_repos(usuario)
    followers = obtener_followers(usuario)

    #print("Followers del usuario:", followers)

    cursor.execute("DELETE FROM repositorios WHERE usuario=%s", (usuario,))
    cursor.execute("DELETE FROM followers WHERE usuario=%s", (usuario,))

    for r in repos:
        cursor.execute("INSERT INTO repositorios (usuario, nombre_repo) VALUES (%s, %s)", (usuario, r))

    for f in followers:
        cursor.execute("INSERT INTO followers (usuario, follower) VALUES (%s, %s)", (usuario, f))

    db.commit()

    # Loop principal
    while True:
        msg = conn.recv(1024).decode()

        if msg == "/repos":
            cursor.execute("SELECT nombre_repo FROM repositorios WHERE usuario=%s", (usuario,))
            datos = cursor.fetchall()
            lista = "\n".join([d[0] for d in datos])
            conn.send(lista.encode())

        elif msg == "/adios":
            conn.send("adios".encode())
            break

        else:
            conn.send("comando no valido".encode())

    conn.close()
    print(f"[-] Cliente desconectado {addr}")

# -----------------------------
# Servidor principal
# -----------------------------
def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("localhost", 9000))
    server.listen(5) #cantidad de conexiones que aceptamos en espera
    print("Servidor escuchando en puerto 9000...")


    while True:
        conn, addr = server.accept() #frena el programa hasta que el cliente se conecte
        hilo = threading.Thread(target=manejar_cliente, args=(conn, addr)) # hilos para que se conecten por separado
        hilo.start()

main()
