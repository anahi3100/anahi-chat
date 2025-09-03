import socket
import threading
import tkinter as tk
from tkinter import simpledialog, font

# Diccionario de emojis (atajos)
emojis = {
    ":)": "😊",
    ":(": "😞",
    ":D": "😃",
    ":P": "😛",
    "<3": "❤️",
    ":/": "😕",
    ";)": "😉",
    ":*": "😘",
    "lol": "😂",
    "fire": "🔥",
    "like": "👍",
    "star": "⭐"
}

class ClienteChat:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.nombre_usuario = None
        self.conectar()
        self.ventana = tk.Tk()
        self.ventana.title("AnahiChat 💬 - Conectado a: " + host)
        self.ventana.configure(bg='#2C3E50')  # Fondo oscuro
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)

        # Configurar fuentes bonitas
        self.fuente_chat = font.Font(family="Arial", size=10)
        self.fuente_boton = font.Font(family="Arial", size=10, weight="bold")

        # Marco para el área de chat
        marco_chat = tk.Frame(self.ventana, bg='#34495E')
        marco_chat.pack(padx=10, pady=10, fill='both', expand=True)

        # Área de chat con scrollbar
        scrollbar = tk.Scrollbar(marco_chat)
        scrollbar.pack(side='right', fill='y')
        
        self.chat_area = tk.Text(marco_chat, state='disabled', height=20, width=50,
                                yscrollcommand=scrollbar.set, font=self.fuente_chat,
                                bg='#2C3E50', fg='#ECF0F1', relief='flat')
        self.chat_area.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.chat_area.yview)

        # Marco para el área de mensaje
        marco_mensaje = tk.Frame(self.ventana, bg='#2C3E50')
        marco_mensaje.pack(padx=10, pady=5, fill='x')

        # Campo de mensaje
        self.entry_msg = tk.Entry(marco_mensaje, width=40, font=self.fuente_chat,
                                 bg='#34495E', fg='#ECF0F1', insertbackground='white',
                                 relief='flat')
        self.entry_msg.pack(side='left', padx=(0, 5), fill='x', expand=True)
        self.entry_msg.bind("<Return>", self.enviar_mensaje)

        # Botón enviar con estilo
        self.send_btn = tk.Button(marco_mensaje, text="Enviar 🚀", command=self.enviar_mensaje,
                                 font=self.fuente_boton, bg='#27AE60', fg='white',
                                 activebackground='#2ECC71', activeforeground='white',
                                 relief='flat', cursor='hand2')
        self.send_btn.pack(side='right')

        # Hilo para recibir mensajes
        self.hilo_recepcion = threading.Thread(target=self.recibir_mensajes)
        self.hilo_recepcion.daemon = True
        self.hilo_recepcion.start()

    def conectar(self):
        try:
            self.sock.connect((self.host, self.port))
            # Pedir nombre de usuario
            root = tk.Tk()
            root.withdraw()
            self.nombre_usuario = simpledialog.askstring("Nombre", "¿Cómo te llamas?")
            root.destroy()
            
            if not self.nombre_usuario:
                self.nombre_usuario = "Anónimo"
                
            self.sock.send(f"[{self.nombre_usuario} se conectó]".encode('utf-8'))
            print("¡Conectado al servidor!")
        except Exception as e:
            print(f"Error conectando: {e}")

    def convertir_emojis(self, texto):
        for atajo, emoji in emojis.items():
            texto = texto.replace(atajo, emoji)
        return texto

    def recibir_mensajes(self):
        while True:
            try:
                mensaje = self.sock.recv(1024).decode('utf-8')
                if mensaje:
                    mensaje_con_emojis = self.convertir_emojis(mensaje)
                    self.mostrar_mensaje(mensaje_con_emojis, False)
            except:
                print("Desconectado.")
                break

    def mostrar_mensaje(self, mensaje, es_mio=True):
        self.chat_area.config(state='normal')
        
        # Configurar colores según quien envía
        if es_mio:
            self.chat_area.tag_config('yo', foreground='#3498DB')  # Azul para mí
            self.chat_area.insert(tk.END, "Tú: " + mensaje + "\n", 'yo')
        else:
            self.chat_area.tag_config('otros', foreground='#E74C3C')  # Rojo para otros
            self.chat_area.insert(tk.END, mensaje + "\n", 'otros')
        
        self.chat_area.config(state='disabled')
        self.chat_area.see(tk.END)

    def enviar_mensaje(self, event=None):
        mensaje = self.entry_msg.get()
        if mensaje:
            try:
                mensaje_final = f"{self.nombre_usuario}: {mensaje}"
                mensaje_con_emojis = self.convertir_emojis(mensaje_final)
                
                self.sock.send(mensaje_con_emojis.encode('utf-8'))
                self.mostrar_mensaje(self.convertir_emojis(mensaje), True)
                self.entry_msg.delete(0, tk.END)
            except:
                print("Error enviando mensaje")

    def cerrar(self):
        try:
            self.sock.send(f"[{self.nombre_usuario} se desconectó]".encode('utf-8'))
        except:
            pass
        self.sock.close()
        self.ventana.destroy()

    def ejecutar(self):
        self.ventana.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    host = simpledialog.askstring("IP del Servidor", 
                                 "Ingresa la IP del servidor:\n(localhost para probar en tu PC)", 
                                 initialvalue="localhost")
    root.destroy()

    if host:
        cliente = ClienteChat(host=host)
        cliente.ejecutar()
    else:
        print("Debes ingresar una IP para conectarte.")