import itertools
from matplotlib import pyplot as plt

# if the given path starts and ends with the two given nodes I return True value, otherwise False
def valid_path(path, node_st, node_end):
    if (path[0] == node_st and path[-1] == node_end):
        return True
    else:
        return False


def valid_lines_in_path(lines_list, path_to_check):
    # for every line contained in path_to_check I verify if it exists or not in lines_list
    for i in range(0, len(path_to_check) - 1):
        if path_to_check[i:i + 2] in lines_list:
            continue
        else:
            return False
    return True


# this function convert a list of strings in only one total string
def list_to_str(list):
    str = ""
    for i in range(0, len(list)):
        str = str + list[i]
    return str


# in this function I create all the available path in the network
def create_all_paths(Network):
    all_paths = []

    # I create two lists, one with all the nodes, one with all the lines
    nodes_list = list(Network.nodes.keys())
    lines_list = list(Network.lines.keys())

    # I create all the possible permutation of the elements in the nodes list
    #   including the ones not using all the elements of the group (subpermutations)
    # In this way I create all possible paths in the network between the existing nodes,
    #   not considering the existing lines
    # NOTE: the range start from 2 since a path is made by two nodes at minimum
    for permutation_length in range(2, len(nodes_list) + 1):
        # generate all the permutation for the current length (permutation_length)
        for p in itertools.permutations(nodes_list, permutation_length):
            # I convert the resulting tupla (p) in a string
            string = "".join(map(str, p))
            # I insert the string (that's a new path) in all_path list
            all_paths.append(string)

    # For each of the created paths, I need to define if it is valid (all the lines present in the path exists) or not.
    # In this last case, I remove it
    # NOTE: I can't just use i as index, instead I must use (i-cont) since popping out elements from
    #      the list reduces its length (using just i index I would try to access not existing elements of the list)
    total_len = len(all_paths)
    cont = 0
    for i in range(0, total_len):
        if valid_lines_in_path(lines_list, all_paths[i - cont]):
            continue
        else:
            index = i - cont
            all_paths.pop(index)
            cont = cont + 1

    return all_paths



def path_conv(path):
    separator = '->'
    path_converted = ''
    for i in range(0, len(path), 1):
        path_converted += path[i:i + 1] + separator
    path_converted = path_converted[:-2]
    return path_converted

def drawline(node1, node2):
    horz=[node1.position[0], node2.position[0]]
    vert=[node1.position[1], node2.position[1]]

    plt.plot(horz, vert, marker='8', linestyle=':', color='b')



