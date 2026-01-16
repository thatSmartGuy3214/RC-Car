from Server import Server
import gc

gc.collect()

server = Server("192.168.4.1", 5555)

server.activate()

server.run()

print("Server shutting down! Turning off Wifi Network")
print("End of program!")

