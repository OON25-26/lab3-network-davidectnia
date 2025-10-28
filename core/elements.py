from math_utils import *
from constants import *
class SignalInformation:
    def __init__(self, signal_power, noise_power, latency, path):
        self.signal_power=signal_power
        self.noise_power=noise_power
        self.latency=latency
        self.path=path

class Node:
    def __init__(self, label, position, connected_nodes, successive):
        self.label=label
        self.position=position
        self.connected_nodes=connected_nodes
        self.successive={}
class Line:
    def __init__(self, label, length, successive):
        self.label=label
        self.length=length
        self.successive={}
    def latency_gen(self, length):
        return length/(2*c/3)
    def noise_gen(self, noise_power, length):
        return noise_power*length*1e-9

