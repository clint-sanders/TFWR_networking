from __builtins__ import *
from datalink_layer import move_to
from data_conversion import str_to_number_list, number_list_to_str
from network_layer import setup_socket_areas, send_to_socket, receive_from_socket, create_full_duplex_socket, non_blocking_loop_call

drone_list = []
new_drone_signal_point_y = 0


def randMessage():
    words = [
        "apple", "river", "mountain", "light", "shadow", "window", "forest", "cloud", "stone", "music",
        "paper", "clock", "dream", "fire", "water", "earth", "wind", "sky", "ocean", "field",
        "bridge", "path", "road", "garden", "flower", "tree", "leaf", "grass", "seed", "root",
        "bird", "horse", "dog", "cat", "mouse", "fish", "whale", "eagle", "wolf", "bear",
        "sun", "moon", "star", "planet", "space", "time", "moment", "memory", "future", "past",
        "story", "book", "page", "letter", "word", "voice", "sound", "silence", "noise", "echo",
        "lightning", "thunder", "rain", "snow", "ice", "storm", "breeze", "heat", "cold", "shade",
        "gold", "silver", "iron", "stone", "wood", "glass", "brick", "metal", "cloth", "leather",
        "circle", "square", "line", "point", "shape", "pattern", "design", "color", "paint", "ink",
        "smile", "laugh", "cry", "thought", "idea", "mind", "brain", "heart", "spirit", "soul",
        "energy", "power", "force", "motion", "speed", "pause", "rest", "sleep", "wake", "dream",
        "truth", "fact", "myth", "belief", "faith", "hope", "fear", "doubt", "trust", "choice",
        "work", "play", "build", "break", "create", "learn", "teach", "grow", "change", "begin",
        "end", "start", "finish", "open", "close", "enter", "leave", "arrive", "travel", "return",
        "friend", "enemy", "family", "child", "parent", "brother", "sister", "neighbor", "stranger", "crowd",
        "city", "village", "home", "house", "room", "door", "wall", "floor", "ceiling", "roof"
    ]
    #num_words = (random()*3)//1
    num_words = 2
    message = ""
    for i in range(num_words):
        message += words[(len(words)*random())//1] + " "

    #message = message[:8]
    return message

NUM_DRONES = 4
def random_drone_data(drone_list):
    drone_index = (random() * (len(drone_list)) // 1)
    return drone_list[drone_index], drone_index

def main():
    clear()

    socket_areas = setup_socket_areas(0, 9, 0, 3)
    if socket_areas == False:
        quick_print("Error setting up communication network")
        return

    send_buf = []

    for i in range(NUM_DRONES):
        drone_data = create_drone(socket_areas)
        if drone_data == False:
            quick_print("Error creating drone")
            break
        drone_list.append(drone_data)
        send_buf.append([])

    for i in range(32):
        drone_data, drone_index = random_drone_data(drone_list)
        send_message_as_str = randMessage()
        print_str = "SENDING " + str(drone_index) + ": " + send_message_as_str


        socket = get_socket_from_drone_data(drone_data)
        send_message = str_to_number_list(send_message_as_str)
        move_to((0,0))
        send_to_socket(socket, send_message)
        quick_print(print_str)
        send_buf[drone_index].append(send_message)
        #close_socket(socket)
        received_message = receive_from_socket(socket)
        if received_message != -1 and received_message != 0 and len(received_message) > 0:
            quick_print("Got message back")
            if received_message == send_buf[drone_index][0]:
                quick_print("Match")
            send_buf[drone_index].pop(0)

    #change_hat(Hats.Carrot_Hat)
    while True:
        for drone_index in range(len(drone_list)):
            socket = get_socket_from_drone_data(drone_list[drone_index])
            non_blocking_loop_call(socket)
            received_message = receive_from_socket(socket)
            if received_message != -1 and received_message != 0 and len(received_message) > 0:
                #quick_print("Got message back")
                if received_message == send_buf[drone_index][0]:
                    quick_print("Match")
                    send_buf[drone_index].pop(0)

        total_length = 0
        for buf in send_buf:
            total_length += len(buf)
        if total_length == 0:
            break

    quick_print("Ending")
    end_message = "QUIT"
    for drone_data in drone_list:
        socket = get_socket_from_drone_data(drone_data)
        send_message = str_to_number_list(end_message)
        send_to_socket(socket, send_message)

    while num_drones() > 1:
        for drone_data in drone_list:
            socket = get_socket_from_drone_data(drone_data)
            non_blocking_loop_call(socket)


def get_drone_id_from_drone_data(drone_data):
    return drone_data[0]


def get_socket_from_drone_data(drone_data):
    return drone_data[1]


def create_drone(socket_areas):
    blocking = False
    socket_duplex = create_full_duplex_socket(socket_areas, blocking)
    if socket_duplex == False:
        quick_print("Could not create socket duplex in create_drone")
        return False

    return create_drone_with_sockets(socket_duplex)


def create_drone_with_sockets(socket_duplex):
    local_socket, drone_socket = socket_duplex
    drone_id = spawn_drone(get_child_function(drone_socket))
    return [drone_id, local_socket]


def do_request(request, bandwidth_readings):
    print_str = number_list_to_str(request)
    quick_print("Received: " + print_str)
    #quick_print("RECEIVED: " + print_str)
    if print_str == "QUIT":
        quick_print("Shutting down")
        return False
    return True

def rand_point():
    return (random()*6)//1

def rand_time():
    return random()*3

def wait(seconds):
    start_time = get_time()
    while get_time()-start_time < seconds:
        pass

def get_child_function(socket):
    def child_function():
        #change_hat(Hats.Carrot_Hat)

        bandwidth_readings = []
        print_str = ""
        while True:
            move_to((rand_point(), rand_point() + 5))
            if len(print_str) > 0:
                print(print_str)
                print_str = ""

            wait(rand_time())
            request = receive_from_socket(socket)
            if request == -1:  # socket is closed
                return
            if request != 0 and len(request) > 0:
                print_str = number_list_to_str(request)
                if do_request(request, bandwidth_readings) == False:
                    return
                send_to_socket(socket, request)

            non_blocking_loop_call(socket)

            #while send_to_socket(parent_socket, request) == False:
            #    pass



    return child_function


main()
