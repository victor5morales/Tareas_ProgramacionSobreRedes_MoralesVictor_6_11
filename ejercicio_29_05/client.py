import socket
import threading
import sys

HOST = "127.0.0.1"
PORT = 12345

def receive_messages(sock, username, stop_event):
    while not stop_event.is_set():
        try:
            data = sock.recv(1024)
            if not data:
                print("\n[Sistema] El servidor se ha desconectado. Presiona Enter para salir.")
                stop_event.set()
                break
            
            respuesta = data.decode('utf-8')
            print(f"\r{respuesta}\n{username}: ", end="", flush=True)
        except Exception:
            break

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.connect((HOST, PORT))
    except ConnectionRefusedError:
        print("Error: No se pudo conectar al servidor. Asegúrate de que server.py esté ejecutándose.")
        return

    while True:
        nombre_usuario = input("ingrese su nombre de usuario: ").strip()
        if nombre_usuario != "":
            print(f"Conectado al servidor como '{nombre_usuario}'. Escribe '/salir' para terminar.")
            s.sendall(nombre_usuario.encode('utf-8'))
            break    
        else:
            print("Debes ingresar un nombre de usuario.")

    stop_event = threading.Event()

    recv_thread = threading.Thread(target=receive_messages, args=(s, nombre_usuario, stop_event))
    recv_thread.daemon = True
    recv_thread.start()

    while not stop_event.is_set():
        try:
            mensaje = input(f"{nombre_usuario}: ")
            
            if stop_event.is_set():
                break

            if mensaje.strip() == "/salir":
                s.sendall(mensaje.encode('utf-8'))
                print("Cerrando conexión...")
                stop_event.set()
                break
            
            if mensaje.strip() != "":
                s.sendall(mensaje.encode('utf-8'))
                
        except (KeyboardInterrupt, EOFError):
            print("\nInterrupción detectada. Cerrando conexión...")
            try:
                s.sendall("/salir".encode('utf-8'))
            except Exception:
                pass
            stop_event.set()
            break
        except Exception as e:
            print(f"\nError al enviar mensaje: {e}")
            stop_event.set()
            break

    s.close()
    print("Desconectado.")
    sys.exit(0)

if __name__ == "__main__":
    main()