import json
import math
from scipy import constants as const
from core.utils import*



class Signal_Information:
    def __init__(self, signal_power, path):
        self.signal_power = signal_power
        self.noise_power = 0.0
        self.latency = 0.0
        self.path = path

    def update_signal_power(self, a):
        self.signal_power = self.signal_power + a

    def update_noise_power(self, a):
        self.noise_power = self.noise_power + a

    def update_latency(self, a):
        self.latency = self.latency + a

    def update_path(self):
        self.path.pop(0)


class Node:
    def __init__(self, label, dict):
        self.label = label
        self.position = dict[label]['position']
        self.connected_nodes = dict[label]['connected_nodes']
        self.successive = {}

    def propagate(self, signal_information, succ_key_line):
        signal_information.update_path()  # calls update path to remove first node
        # the successive for a node is a line,
        # if the successive of our node is equal to "finished" string it means that we concluded the path of our signal
        # otherwise I call the propagate method of next line
        if succ_key_line == "finished":
            return 0
        else:
            # we call the propagate for the successive line (this propagate method is the one of the line, not of the Node!)
            succ_line = self.successive[succ_key_line]
            succ_line.propagate(signal_information, succ_key_line[1])


class Line:
    def __init__(self, label, length):
        self.label = label
        self.length = length
        self.successive = {}

    def latency_generation(self):
        return (2 * self.length) / ((2 / 3) * const.c)

    def noise_generation(self, signal_power):
        return 1e-9 * signal_power * self.length

    #
    def propagate(self, signal_information, succ_key_node):
        # update of the noise_power of the signal
        signal_information.update_noise_power(self.noise_generation(signal_information.signal_power))
        # update of the latency of the signal
        signal_information.update_latency(self.latency_generation())

        # extraction of the next node of the path (through the label passed as argument)
        succ_node = self.successive[succ_key_node]

        # If the first element of the path list is equal to the last one it means
        #    the path is finished and there is not a next line
        if signal_information.path[0] == signal_information.path[-1]:
            next_line = "finished"
        else:
            next_line = signal_information.path[0] + signal_information.path[1]

        # call the propagate of the successive node (this propagate method is the one of the Node not of the Line!!!)
        succ_node.propagate(signal_information, next_line)


class Network:
    def __init__(self, jsonfile):
        self.nodes = {}
        self.lines = {}

        # translation of json file in a dictionary
        with open(jsonfile, "r") as f:
            data = json.load(f)

        # creation of node instances
        for key in data:
            key = Node(key, data)
            # population of nodes dictionary
            self.nodes[key.label] = key

        # creation of line instances
        for key in data:
            # Extraction of coordinates of the node I'm analyzing
            p1 = (data[key]['position'][0], data[key]['position'][1])
            # for every node I do a sub_cycle to read all its connected nodes
            for i in range(0, len(data[key]['connected_nodes'])):
                # Extraction of coordinates of the connected_node I'm considering
                p2 = (data[data[key]['connected_nodes'][i]]['position'][0],
                      data[data[key]['connected_nodes'][i]]['position'][1])
                # concatenation for the line label
                name_line = key + data[key]['connected_nodes'][i]
                # creation of the instance line
                name_line = Line(name_line, math.dist(p1, p2))
                # population of "lines" dictionary
                self.lines[name_line.label] = name_line

    # population of the instances of the class network object
    def connect(self):
        # population of "successive" instance of "lines" list
        for key in self.lines:
            # insertion of last element of the label string as the value of a key named 'node'
            self.lines[key].successive[self.lines[key].label[-1]] = self.nodes[self.lines[key].label[-1]]

        # population of the "successive" instance of "nodes" list
        for key2 in self.nodes:
            for i in range(0, len(self.nodes[key2].connected_nodes)):
                # the concatenation "key2 + self.nodes[key2].connected_nodes[i]" is the line string I want to insert
                # I use it both as key in the dictionary "successive" and key in the lines "dictionary"
                # In this way I copy the object line I'm interested in into the "successive" dictionary
                self.nodes[key2].successive[key2 + self.nodes[key2].connected_nodes[i]] = self.lines[
                    key2 + self.nodes[key2].connected_nodes[i]]

    def find_paths(self, node1, node2):

        # population of the list "all_path" with all the possible paths in the network
        all_paths = create_all_paths(self)

        # for every path I check if it is valid (I keep it) or not (I remove it)
        # Valid path when it starts and finish with my start and end node, otherwise not valid path
        cont = 0
        total_len = len(all_paths)
        # NOTE: I can't just use i as index, instead I must use (i-cont) since popping out elements from
        #       the list reduces its length (using just i index I would try to access not existing elements of the list)
        for i in range(0, total_len):
            if valid_path(all_paths[i - cont], node1.label, node2.label):
                continue
            else:
                index = i - cont
                all_paths.pop(index)
                cont = cont + 1

        # at the end of the for loop all the remained paths are only the valid ones (from my start node to the end node)
        return all_paths

    # propagates the signal information through the path specified in it and returns the modified spectral information
    def propagate(self, signal_information):
        # extraction of the label of first node in the path
        label_node1 = signal_information.path[0]
        # "str_line" is the line label I pass to "propagate" method of the first node of the path as next line
        str_line = str(signal_information.path[0]) + str(signal_information.path[1])
        # start of the propagation of the signal through the path calling the propagate method of the first node
        self.nodes[label_node1].propagate(signal_information, str_line)
        # return the signal with the modified spectral information
        return signal_information


    def draw(self):
        for node in self.nodes.keys():
            nodestart = self.nodes[node]
            for conn in self.nodes[node].connected_nodes:
                nodefinish = self.nodes[conn]

                drawline(nodestart, nodefinish)

                # evaluate distance to print it on the plot and place it in the middle point
                distance = math.sqrt(math.dist(nodestart.position,nodefinish.position))
                middlex, middley = (nodefinish.position[0] + nodestart.position[0]) / 2, (
                        nodefinish.position[1] + nodestart.position[1]) / 2

                plt.text(middlex, middley, "{:.1f}".format(distance), fontsize=10, ha='center', va='bottom', color='r')
                plt.text(nodestart.position[0], nodestart.position[1], nodestart.label, fontsize=15, ha='right',
                         va='bottom', color='b')
                plt.text(nodefinish.position[0], nodefinish.position[1], nodefinish.label, fontsize=15, ha='right',
                         va='bottom', color='b')
        plt.xlabel('X-position')
        plt.ylabel('Y-position')
        plt.title('Network Topology')
        
        plt.savefig('./results/network.png', dpi=100)
        plt.show()
