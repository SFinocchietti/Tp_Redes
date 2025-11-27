import socket

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", 9000))

    usuario = input("Ingresá tu usuario de GitHub: ")
    client.send(usuario.encode())

 # Mensaje de instrucciones (solo una vez)
    print("\nComandos disponibles:")
    print(f"  /repos  → Ver repositorios del usuario: {usuario}")
    print("  /adios  → Finalizar el programa\n")

    while True:
        msg = input("> ")  # acá ya NO repetimos instrucciones cada loop

        # ---- VALIDACIÓN DE COMANDOS ----
        if msg not in ("/repos", "/adios"):
            print("  Comando inválido. Usá solo:")
            print("   /repos → ver repositorios")
            print("   /adios → salir del programa")
            continue  # vuelve al inicio del loop sin enviar nada
        # ---------------------------------


        client.send(msg.encode())
        
        if msg == "/adios":
            respuesta = client.recv(1024).decode()
            print("Servidor:", respuesta)
            break

        respuesta = client.recv(1024).decode()
        print("Servidor:\n", respuesta)

    print("\nPrograma finalizado.")
    client.close()

main()
