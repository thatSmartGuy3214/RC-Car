import socket
ADDR = "192.168.4.1"
PORT = 5555
UDP_PORT = 7777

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


class Client:
    def __init__(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        #self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.connected = False

    def connect(self):
        try:
            self.socket.connect((ADDR, PORT))
            self.connected = True

            self.send(to_byte(CONNECT))
            print("sent!")
            msg = self.receive()
            if msg == ACK:
                print(f"Connected to server at: {(ADDR, PORT)}")
                
        except Exception as E:
            print(E)
            print("Did not connect!")
            self.connected = False

    def disconnect(self, kill_server=False):
        if not kill_server:
            msg = to_byte(DISCONNECT)
        else:
            msg = to_byte(OFF)

        self.send(msg)
        self.connected = False
        self.socket.close()

        # Create a new socket
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def send(self, msg):
        if self.connected:
            self.socket.send(msg)

    def receive(self):
        if self.connected:
            msg = self.socket.recv(1024)
            return from_byte(msg)

    def forward(self):
        return to_byte(FORWARD)

    def backward(self):
        return to_byte(BACKWARD)

    def left(self):
        return to_byte(LEFT)

    def right(self):
        return to_byte(RIGHT)

    def alive(self):
        return to_byte(STILL_ALIVE)

    def stop(self):
        return to_byte(STOP)

    
    



