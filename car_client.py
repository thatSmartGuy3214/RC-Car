import socket
ADDR = "192.168.4.1"
PORT = 5555

tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def connect():
    try:
        tcp_socket.connect((ADDR, PORT))
        print("connected")
        return True
    except Exception as E:
        print("Failed to Connect!")
        return False


def send_msg(msg):
    data = msg.encode("utf-8")
    tcp_socket.send(data)


connect()
send_msg("DRIVER!")
input()
send_msg("Hello there!")
input()
send_msg("Hello there!")
input()
send_msg("DISCONNECT!")

print("Done")

tcp_socket.close()

