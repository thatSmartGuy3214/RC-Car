try:
  import usocket as socket
except:
  import socket

class Server:
    def __init__(self, ip_address, port):
        self.ip = ip_address
        self.port = port
        
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.is_active = False
        self.driver_connected = False
        self.driver = None
    
    def activate(self):
        try:
            self.socket.bind((self.ip, self.port))
            print(f"Server is active on: ({self.ip},{self.port})")
            self.is_active = True
        except:
            print("Failed to connect")
    
    def run(self):
        while self.is_active:
            if not self.driver_connected:
                socket, addr = self.socket.accept()
                
                if socket.recv(1024).decode() == "DRIVER!":
                    self.driver_connected = True
                    self.driver = (socket, addr)
                    print(f"Driver connected! Address: {addr}")
            else:
                msg = self.driver.recv(1024).decode("utf-8")
                
                print(msg)
                
                if msg == "DISCONNECT!":
                    print("driver disconnected!")
                    self.driver = None
                    self.driver_connected = False
                elif msg == "OFF!!":
                    self.active = False
                
            