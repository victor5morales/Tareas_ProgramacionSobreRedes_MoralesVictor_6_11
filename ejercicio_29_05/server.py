import socket
import threading
import sys

hostname = socket.gethostname()
ip = socket.gethostbyname(hostname)
print("Your Computer name is: " + hostname)
print("Your computer IP Adress is: " + ip)

HOST = "127.0.0.1"
PORT = 12345

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(10) 

print(f"El servidor está escuchando en el puerto {PORT}")

clients = []
clients_lock = threading.Lock()

def broadcast(message, sender_socket=None):
    mensaje_codificado = message.encode('utf-8')
    with clients_lock:
        to_remove = []
        for client_socket, username in clients:
            if client_socket != sender_socket:
                try:
                    client_socket.sendall(mensaje_codificado)
                except Exception:
                    to_remove.append((client_socket, username))
        
        for client in to_remove:
            if client in clients:
                clients.remove(client)
                try:
                    client[0].close()
                except Exception:
                    pass
                print(f"[Sistema] Conexión limpia con {client[1]} eliminada debido a un error de envío.")

def handle_client(client_socket, address):
    username = ""
    try:
        username = client_socket.recv(1024).decode('utf-8').strip()
        if not username:
            client_socket.close()
            return
            
        print(f"Se estableció una conexión con {address} como '{username}'")
        
        with clients_lock:
            clients.append((client_socket, username))
            
        broadcast(f"\n[Servidor] {username} se ha unido al chat", client_socket)
        
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
                
            mensaje = data.decode('utf-8').strip()
            
            if mensaje == "/salir":
                break
                
            elif mensaje == "/ayuda":
                ayuda_msg = "\nComandos disponibles:\n 1) /ayuda: muestra los comandos existentes\n 2) /salir: cierra la conexión con el servidor\n"
                client_socket.sendall(ayuda_msg.encode('utf-8'))
                
            elif mensaje:
                print(f"{username}: {mensaje}")
                broadcast(f"{username}: {mensaje}", client_socket)
                
    except Exception as e:
        print(f"[Error] Error manejando al cliente {username or address}: {e}")
    finally:
        client_socket.close()
        with clients_lock:
            for client in clients:
                if client[0] == client_socket:
                    clients.remove(client)
                    break
        
        if username:
            print(f"El cliente {username} se ha desconectado.")
            broadcast(f"[Servidor] {username} ha salido del chat!")
        else:
            print(f"La conexión con {address} se ha cerrado.")

def accept_connections():
    while True:
        try:
            client_socket, address = server_socket.accept()
            client_thread = threading.Thread(target=handle_client, args=(client_socket, address))
            client_thread.daemon = True
            client_thread.start()
        except Exception as e:
            break

accept_thread = threading.Thread(target=accept_connections)
accept_thread.daemon = True
accept_thread.start()

print("Servidor listo. Escribe un mensaje en la consola para difundirlo a todos o '/salir' para apagar el servidor.\n")

while True:
    try:
        admin_input = input()
        if admin_input.strip() == "/salir":
            print("Cerrando el servidor...")
            with clients_lock:
                for client_socket, username in clients:
                    try:
                        client_socket.sendall("[Servidor] El servidor se está cerrando. Desconectando...".encode('utf-8'))
                        client_socket.close()
                    except Exception:
                        pass
                clients.clear()
            break
        elif admin_input.strip():
            broadcast(f"[Servidor (Admin)]: {admin_input}")
    except (KeyboardInterrupt, SystemExit):
        print("\nApagando servidor...")
        break

server_socket.close()
sys.exit(0)