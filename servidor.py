import socket
import threading

class ServidorChat:
    def __init__(self, host='localhost', port=12345):
        self.clientes = []
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind((host, port))
        self.sock.listen(5)
        print(f"Servidor escuchando en {host}:{port}")

    def broadcast(self, mensaje, cliente_origen):
        for cliente in self.clientes:
            if cliente != cliente_origen:
                try:
                    cliente.send(mensaje)
                except:
                    self.clientes.remove(cliente)

    def manejar_cliente(self, cliente, direccion):
        print(f"Conexión establecida desde {direccion}")
        self.clientes.append(cliente)
        while True:
            try:
                mensaje = cliente.recv(1024)
                if mensaje:
                    self.broadcast(mensaje, cliente)
                else:
                    break
            except:
                self.clientes.remove(cliente)
                break

    def iniciar(self):
        while True:
            cliente, direccion = self.sock.accept()
            hilo = threading.Thread(target=self.manejar_cliente, args=(cliente, direccion))
            hilo.daemon = True
            hilo.start()

if __name__ == "__main__":
    servidor = ServidorChat()
    servidor.iniciar()