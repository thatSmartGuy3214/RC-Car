try:
  import usocket as socket
except:
  import socket
  
from machine import PIN
  
# PINS
LEFT_MOTOR_PIN_NUM = 13
RIGHT_MOTOR_PIN_NUM = 14

class Server:
    def __init__(self, ip_address, port):
        self.ip = ip_address
        self.port = port
        
        self.left_pin = Pin(LEFT_MOTOR_PIN_NUM, Pin.OUT)
        self.right_pin = Pin(RIGHT_MOTOR_PIN_NUM, Pin.OUT)
        self.onboard_pin = Pin(2, Pin.OUT)
        
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.is_active = False
        self.driver_connected = False
        self.driver = None
    
    def activate(self):
        try:
            self.socket.bind((self.ip, self.port))
            self.socket.listen(1)
            print(f"Server is active on: ({self.ip},{self.port})")
            self.onboard_pin.value(1)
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
                msg = self.driver[0].recv(1024).decode("utf-8")
                
                print(msg)
                
                if msg == "DISCONNECT!":
                    print("driver disconnected!")
                    self.driver[0].send("DISCONNECT!".encode("utf-8"))
                    self.driver = None
                    self.driver_connected = False
                elif msg == "OFF!!":
                    self.active = False
                
            
