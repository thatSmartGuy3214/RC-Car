# Application will be in here.
# Don't question the code please. I am being super lazy here :)

from kivy.core.window import Window

#Window.fullscreen = "auto"

from car_client import *
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout

import threading
import time

car_client = Client()

def test_controls():
    car_client.connect()

    msgs = [car_client.forward, car_client.backward, car_client.left, car_client.right, car_client.alive, car_client.stop]

    if car_client.connected == False:
        return
    
    for msg in msgs:
        data = msg()
        car_client.send(data)
        print("sleep")
        time.sleep(1.5)
        if car_client.receive() == ACK:
            print("Message Acknowledged!")

    car_client.disconnect()
    print("End of test!")


#test_controls()

class Controls(FloatLayout):
    def connection(self):
        if not car_client.connected:
            car_client.connect()
            print("Connected!")

            self.ids.status.text = "Status: Connected!"
            self.ids.status.color = (0, 1, 0, 1)
            self.ids.connection.text = "Disconnect"
        else:
            car_client.disconnect()
            print("Disconnected!")

            self.ids.status.text = "Status: Not Connected!"
            self.ids.status.color = (1, 0, 0, 1)
            self.ids.connection.text = "Connect"
    
    def stop(self):
        car_client.send(car_client.stop())

    def forward(self):
        car_client.send(car_client.forward())

    def backward(self):
        car_client.send(car_client.backward())

    def left(self):
        car_client.send(car_client.left())

    def right(self):
        car_client.send(car_client.right())

class MainApp(App):
    def build(self):
        return Controls()
    
MainApp().run()
