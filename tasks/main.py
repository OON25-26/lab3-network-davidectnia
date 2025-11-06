import pandas as pd
from core.elements import*
import math
from core.utils import*



#open json and create network
net1 = Network("./resources/nodes.json")
net1.connect()
net1.draw()
#set the starting value of the signal power
signalPower = 0.001

#create the dictionary for the dataframe
data = {'Path': [], 'Total accumulated latency':[], 'Total accumulated noise': [], 'SNR [dB]': [] }

#cycle on the nodes of the net
for i in net1.nodes:
    #nested cycle of the nodes of the nets
    for j in net1.nodes:
        #if the two nodes are different evaluate the path
        if i != j:
            #evaluate all possible paths between two nodes
            roads = net1.find_paths(net1.nodes[i],net1.nodes[j])
            #for each path we now do the requested calculation
            for road in roads:
                path = list(road) #we transform the path in list from string
                signalInfo = Signal_Information(signalPower, path) #we generate the signal for this path
                net1.propagate(signalInfo) #we propagate the signal through the path
                #we put the values for our path in the dictionary
                data['Path'].append(path_conv(road)) #path_conv converts 'ABC' into 'A->B->C'
                data['Total accumulated latency'].append(signalInfo.latency)
                data['Total accumulated noise'].append(signalInfo.noise_power)
                data['SNR [dB]'].append(10*math.log(signalInfo.signal_power/signalInfo.noise_power))
        else:
            continue

#generate the dataframe
df = pd.DataFrame(data)



