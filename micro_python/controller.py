from machine import Pin, PWM


# Pins
PIN_ENA = 16 # PWM signal for speed control of motor A.
PIN_ENB = 17 # PWM signal for speed control of motor B.

# Direction control of motor channel A (Left wheel)
PIN_IN1 = 18
PIN_IN2 = 19

# Direction control of motor channel B (Right wheel)
PIN_IN3 = 22
PIN_IN4 = 23

MAX = 1023

# PWM duty goes from 0-255

class Controller:
    def __init__(self):
        self.ena = Pin(PIN_ENA, Pin.OUT)
        self.enb = Pin(PIN_ENB, Pin.OUT)
        
        freq = 2000
        self.duty_cycle = MAX
        self.p_ena = PWM(self.ena, freq)
        self.p_enb = PWM(self.enb, freq)
        
        self.p_ena.duty(self.duty_cycle)
        self.p_enb.duty(self.duty_cycle)
        
        self.in1 = Pin(PIN_IN1, Pin.OUT)
        self.in2 = Pin(PIN_IN2, Pin.OUT)
        self.in3 = Pin(PIN_IN3, Pin.OUT)
        self.in4 = Pin(PIN_IN4, Pin.OUT)
        
        self.onboard_pin = Pin(2, Pin.OUT)
    
    def stop(self):
        self.in1.value(0)
        self.in2.value(0)
        self.in3.value(0)
        self.in4.value(0)
        
    def move_forward(self):
        # Turn motor A clockwise, Note: I may be swapping polarities, so this is why this might not make much sense
        self.in1.value(0)
        self.in2.value(1)
        
        # Turn motor B clockwise
        self.in3.value(1)
        self.in4.value(0)
    
    def move_backward(self):
        # Turn motor A clockwise Note: I may be swapping polarities, so this is why this might not make much sense
        self.in1.value(1)
        self.in2.value(0)
        
        # Turn motor B clockwise
        self.in3.value(0)
        self.in4.value(1)
    
    def move_left(self):
        # Motor A: Note: I may be swapping polarities, so this is why this might not make much sense
        self.in1.value(0)
        self.in2.value(1)
        self.in3.value(0)
        self.in4.value(0)
    
    def move_right(self):
        self.in1.value(0)
        self.in2.value(0)
        self.in3.value(1)
        self.in4.value(0)
        
    




