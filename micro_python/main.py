from Server import Server
from controller import Controller
import gc

gc.collect()

def test():
    # Controller test
    controller = Controller()
    controller.move_forward()

    count = 100000

    print(controller.in1.value())
    print(controller.in3.value())

    for i in range(count):
        pass

    controller.stop()
    print("stop")

    for i in range(count):
        pass

    controller.move_backward()

    for i in range(count):
        pass

    controller.stop()

    for i in range(count):
        pass

    controller.move_left()

    for i in range(count):
        pass

    controller.stop()

    for i in range(count):
        pass

    controller.move_right()

    for i in range(count):
        pass

    controller.stop()


server = Server("192.168.4.1", 5555)

server.activate()

server.run()

print("Server shutting down! Turning off Wifi Network")
print("End of program!")





