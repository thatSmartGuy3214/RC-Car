try:
  import usocket as socket
except:
  import socket
  
from controller import Controller

# Messages
# Going to use a byte to communicate instructions
CONNECT = 253
DISCONNECT = 254
OFF = 255
FORWARD = 1
BACKWARD = 2
LEFT = 3
RIGHT = 4
STOP = 5
ACK = 6
STILL_ALIVE = 7 # Pulse packet to check if there is still a connection

def to_byte(msg):
    return int.to_bytes(msg)

def from_byte(msg):
    return int.from_bytes(msg)

class Server:
    def __init__(self, ip_address, port):
        self.ip = ip_address
        self.port = port
        
        self.controller = Controller()
        
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.is_active = False
        self.driver_connected = False
        self.driver = None
        self.debug = True
    
    def activate(self):
        try:
            self.socket.bind((self.ip, self.port))
            self.socket.listen(1)
            print(f"Server is active on: ({self.ip},{self.port})")
            self.is_active = True
        except:
            print("Failed to connect")
    
    def run(self):
        while self.is_active:
            if not self.driver_connected:
                sock, addr = self.socket.accept()
                
                msg = from_byte(sock.recv(1024))
                
                if msg == CONNECT:
                    self.driver_connected = True
                    self.driver = (sock, addr)
                    self.driver[0].send(to_byte(ACK))
                    print(f"Driver connected! Address: {addr}")
                    self.controller.onboard_pin.value(1)
            else:
                msg = self.driver[0].recv(1024)
                decoded_msg = from_byte(msg)
                
                if decoded_msg == DISCONNECT:
                    print("Driver disconnected")
                    #self.driver[0].send(to_byte(ACK))
                    self.driver = None
                    self.driver_connected = False
                    self.controller.onboard_pin.value(0)
                elif decoded_msg == OFF:
                    print("Turning car off")
                    #self.driver[0].send(to_byte(ACK))
                    self.is_active = False
                    self.controller.onboard_pin.value(0)
                elif decoded_msg == STILL_ALIVE and self.debug:
                    print("Driver is still connected!")
                elif decoded_msg == STOP:
                    self.controller.stop()
                    #self.driver[0].send(to_byte(ACK))
                elif decoded_msg == FORWARD:
                    self.controller.move_forward()
                    #self.driver[0].send(to_byte(ACK))
                elif decoded_msg == BACKWARD:
                    self.controller.move_backward()
                    #self.driver[0].send(to_byte(ACK))
                elif decoded_msg == LEFT:
                    self.controller.move_left()
                    #self.driver[0].send(to_byte(ACK))
                elif decoded_msg == RIGHT:
                    self.controller.move_right()
                    #self.driver[0].send(to_byte(ACK))
                    
                
            


