from __builtins__ import *
from data_conversion import *
from datalink_layer import move_to, get_acknowledgement_point, write_nibble_buffer, read_nibble_buffer, set_writing_flag
from datalink_layer import write_nibble, read_nibble

HEADER = 0
DATA = 1
DONE_RECEIVING = 0
RECEIVING_SIGNAL = 1
socket_id_counter = 0

# data_transfer_area coordinates have to be 0 or greater and less than world size, and must have an area of at least 8
def left_right_bottom_top_sanity_ckeck(x_left, x_right, y_bottom, y_top):
    if x_left < 0 or x_right >= get_world_size():
        quick_print("Error: coordinates are out of bounds")
        return False
    if y_bottom < 0 or y_top >= get_world_size():
        quick_print("Error: coordinates are out of bounds")
        return False
    if x_right < x_left:
        quick_print("Error: right point is left of left point. Swapping")
        x_left, x_right = x_right, x_left
    if y_top < y_bottom:
        quick_print("Error: top point is below bottom point. Swapping")
        y_bottom, y_top = y_top, y_bottom

    return x_left, x_right, y_bottom, y_top

def transfer_area_sanity_check(x_left, x_right, y_bottom, y_top):
    sanity_check = left_right_bottom_top_sanity_ckeck(x_left, x_right, y_bottom, y_top)
    if sanity_check == False:
        quick_print("transfer_area_sanity_check failed")
    x_left, x_right, y_bottom, y_top = sanity_check

    if x_right - x_left <= 0 and y_top - y_bottom <= 0:
        quick_print("Error: data transfer area is too small")
        return

    width = x_right - x_left + 1
    height = y_top - y_bottom + 1

    if width * height < 2:
        quick_print("Error: data transfer area is too small (less than 2).")
        return
    return (x_left, x_right, y_bottom, y_top)


def setup_data_transfer_area(x_left, x_right, y_bottom, y_top):
    sane_area = transfer_area_sanity_check(x_left, x_right, y_bottom, y_top)
    if sane_area == None:
        # All error messages should have been handled in transfer_area_sanity_check
        return
    (x_left, x_right, y_bottom, y_top) = sane_area

    width = x_right - x_left + 1
    height = y_top - y_bottom + 1
    # The data transfer path uses a switchback motion
    point_list = []
    for y in range(y_bottom, y_bottom + height):
        if y % 2 == 1:  # Go left
            for x in range(x_left + width - 1, x_left - 1, -1):
                point_list.append((x, y))
        else:  # Go right
            for x in range(x_left, x_left + width):
                point_list.append((x, y))

    # The first point in location_list will be the acknowledgement_point. Removing it from location_list.
    acknowledgement_point = point_list.pop(0)
    data_point_list = point_list
    data_transfer_area = [acknowledgement_point, data_point_list]
    return data_transfer_area

def create_socket_area(x_left, y_bottom):
    open_flag = False
    white_data_area = setup_data_transfer_area(x_left, x_left + 1, y_bottom, y_bottom + 1)
    white_signal_area = [x_left + 2, y_bottom]
    black_data_area = setup_data_transfer_area(x_left + 3, x_left + 4, y_bottom, y_bottom + 1)
    black_signal_area = [x_left + 2, y_bottom + 1]
    return [open_flag, white_data_area, white_signal_area, black_data_area, black_signal_area]

def get_open_flag_from_socket_area(socket_area):
    return socket_area[0]
def set_open_flag_in_socket_area(socket_area, flag = True):
    socket_area[0] = flag
def get_white_data_area_from_socket_area(socket_area):
    return socket_area[1]
def get_white_signal_area_from_socket_area(socket_area):
    return socket_area[2]
def get_black_data_area_from_socket_area(socket_area):
    return socket_area[3]
def get_black_signal_area_from_socket_area(socket_area):
    return socket_area[4]

def setup_socket_areas(x_left, x_right, y_bottom, y_top):
    sanity_check = left_right_bottom_top_sanity_ckeck(x_left, x_right, y_bottom, y_top)
    if sanity_check == False:
        quick_print("setup_socket_area failed")
    x_left, x_right, y_bottom, y_top = sanity_check

    width = x_right - x_left + 1
    height = y_top - y_bottom + 1

    if width % 5 != 0:
        quick_print("socket_area needs a width divisible by 5")
        return False

    if height % 2 != 0:
        quick_print("socket_area needs a height divisible by 5")
        return False

    socket_areas = []
    for y in range(0, height, 2):
        for x in range(0, width, 5):
            socket_areas.append(create_socket_area(x, y))

    return socket_areas


def signal_drone_to_receive(socket):
    # drone waits at acknowledgement_point until a bush is planted. Set to soil for it to wait until ready.
    drone_signal_point = get_signal_point_from_socket(socket)
    data_transfer_area = get_data_transfer_area_from_socket(socket)
    acknowledgement_point = get_acknowledgement_point(data_transfer_area)
    blocking = get_blocking_from_socket(socket)
    if blocking == False:
        move_to(drone_signal_point)
        state = read_nibble()
        if state == RECEIVING_SIGNAL:  # Can't send signal while it's already receiving another message
            return False

    set_writing_flag(acknowledgement_point)
    set_signal_to_receive(drone_signal_point)
    return True


def set_signal_to_receive(drone_signal_point):
    move_to(drone_signal_point)
    signal = read_nibble()
    if signal == RECEIVING_SIGNAL:  # Can't send signal while it's already receiving another message
        quick_print("Waiting on drone at: " + str(drone_signal_point[0]) + ", " + str(drone_signal_point[1]))
        while read_nibble() == RECEIVING_SIGNAL:
            do_a_flip()
    write_nibble(RECEIVING_SIGNAL)


def set_signal_to_done_receiving(socket):
    drone_signal_point = get_signal_point_from_socket(socket)
    move_to(drone_signal_point)
    write_nibble(DONE_RECEIVING)


def receive_signal(socket):
    drone_signal_point = get_signal_point_from_socket(socket)
    move_to(drone_signal_point)
    flag = read_nibble()
    return flag == RECEIVING_SIGNAL


def wait_for_receive_signal(socket):  # Blocking
    drone_signal_point = get_signal_point_from_socket(socket)
    move_to(drone_signal_point)
    if get_blocking_from_socket(socket):
        while receive_signal(socket) == False:
            do_a_flip()
        return True
    return receive_signal(socket)


def get_new_socket_area(socket_areas):
    for socket_area in socket_areas:
        if get_open_flag_from_socket_area(socket_area) == False:
            set_open_flag_in_socket_area(socket_area, True)
            return socket_area
    return False


def create_full_duplex_socket(socket_areas, blocking=True):
    socket_area = get_new_socket_area(socket_areas)
    if socket_area == False:
        return False
    # white and black sockets are symmetrical half-duplex sockets, when combined they form a full duplex socket.
    # On one end, the white socket the "send" socket, and the black socket is the "receive" socket
    # On the other end, the black socket the "send" socket, and the white socket is the "receive" socket
    white_socket = create_half_duplex_socket(get_white_data_area_from_socket_area(socket_area),
                                             get_white_signal_area_from_socket_area(socket_area), blocking)
    black_socket = create_half_duplex_socket(get_black_data_area_from_socket_area(socket_area),
                                             get_black_signal_area_from_socket_area(socket_area), blocking)
    set_signal_to_done_receiving(white_socket)  # at initialization, it's equivalent to say it's done receiving
    set_signal_to_done_receiving(black_socket)  # at initialization, it's equivalent to say it's done receiving
    return [white_socket, black_socket], [black_socket, white_socket]


def create_half_duplex_socket(data_transfer_area, recv_signal_point, blocking):
    global socket_id_counter
    socket = [data_transfer_area, recv_signal_point, create_send_dictionary(), create_receive_dictionary(), [], 0, blocking, socket_id_counter, []]
    socket_id_counter += 1
    set_recv_buffer_status_for_socket(socket, HEADER, 4, [])
    return socket

def get_data_transfer_area_from_socket(socket):
    return socket[0]

def get_signal_point_from_socket(socket):
    return socket[1]

def get_send_dictionary_from_socket(socket):
    return socket[2]

def get_receive_dictionary_from_socket(socket):
    return socket[3]

def get_send_buffer_from_socket(socket):
    return socket[4]

def get_receive_status_from_socket(socket):
    return socket[5]

def set_recv_buffer_status_for_socket(socket, message_type, num_to_receive, data):
    socket[5] = [message_type, num_to_receive, data]

def get_message_type_from_status(status):
    return status[0]
def get_message_length_from_status(status):
    return status[1]
def get_receive_buffer_from_status(status):
    return status[2]
def get_fully_recieved_from_status(status):
    return status[3]

def get_blocking_from_socket(socket):
    return socket[6]

def get_socket_id(socket):
    return socket[7]

def get_recieved_messages_list(socket):
    return socket[8]

def get_bit_depth(send_dictionary):
    code = send_dictionary[1]
    if code < 512:
        return 9
    if code < 1024:
        return 10
    if code < 2048:
        return 11
    return 12


def get_compressed_message_type(bit_depth):
    if bit_depth == 9:
        return 2
    if bit_depth == 10:
        return 3
    if bit_depth == 11:
        return 4
    return 5


def get_header(message_type, message_length):
    header = [message_type]
    message_length_buffer = convert_9_bit_data_to_nibbles([message_length])
    for item in message_length_buffer:
        header.append(item)
    return header


def send_to_socket(full_socket, data):
    send_socket = full_socket[0]
    send_to_socket_buffer(send_socket, data)
    physically_send_buffer(send_socket)


def receive_from_socket(full_socket):
    recv_socket = full_socket[1]
    physically_receive_buffer(recv_socket)
    return read_recv_buffer(recv_socket)


def non_blocking_loop_call(full_socket):
    send_socket = full_socket[0]
    recv_socket = full_socket[1]
    physically_send_buffer(send_socket)
    physically_receive_buffer(recv_socket)


def send_to_socket_buffer(socket, data):
    send_dictionary = get_send_dictionary_from_socket(socket)
    if len(data) > 127:
        quick_print("Error: message length too large. Expect the unexpected")
        data = data[127:]
    # Message type
    # < 64 bytes messages:
    # 0 header
    # 1 uncompressed 8 bit data
    # 2 compressed 9 bit data
    # 3 compressed 10 bit data
    # 4 compressed 11 bit data
    # 5 compressed 12 bit data

    compress = True
    if compress:
        compressed_message = compress_lzw(data, send_dictionary)
        # While this data can be up to 12 bits in size, the actual bit depth is usually lower.
        bit_depth = get_bit_depth(send_dictionary)
        message_type = get_compressed_message_type(bit_depth)
        if message_type == 2:  # compressed 9 bit data
            nibble_message = convert_9_bit_data_to_nibbles(compressed_message)
        elif message_type == 3:  # compressed 10 bit data
            nibble_message = convert_10_bit_data_to_nibbles(compressed_message)
        elif message_type == 4:  # compressed 11 bit data
            nibble_message = convert_11_bit_data_to_nibbles(compressed_message)
        elif message_type == 5:  # compressed 12 bit data
            nibble_message = convert_12_bit_data_to_nibbles(compressed_message)
        else:
            quick_print("Error: invalid message type in send_message")
            return
    else:
        message_type = 1
        nibble_message = convert_8_bit_data_to_nibbles(data)

    header = get_header(message_type, len(nibble_message))
    send_buffer = get_send_buffer_from_socket(socket)
    send_buffer.append((True, 0, header))
    send_buffer.append((False, message_type, nibble_message))


def physically_send_buffer(socket):
    send_buffer_queue = get_send_buffer_from_socket(socket)
    if len(send_buffer_queue) == 0:
        return True

    need_signal, message_type, send_buffer = send_buffer_queue[0]

    # If this is a new message, we need to signal we're sending it
    if need_signal:
        if signal_drone_to_receive(socket) == False:
            return False

    # If we can't send the full message this time, we don't need a signal the next time
    need_signal = False
    send_buffer_queue[0] = need_signal, message_type, send_buffer

    data_transfer_area = get_data_transfer_area_from_socket(socket)
    while len(send_buffer) > 0:
        if write_nibble_buffer(send_buffer, data_transfer_area, get_blocking_from_socket(socket)) == False:
            return False
        if len(send_buffer) == 0:
            if message_type == HEADER:
                #quick_print("Sent header")
                need_signal, message_type, send_buffer = send_buffer_queue[1]
                send_buffer_queue.pop(0)
            else:
                #quick_print("Sent message")
                send_buffer_queue.pop(0)
                return True


def read_recv_buffer(socket):
    received_messages_list = get_recieved_messages_list(socket)

    if len(received_messages_list) == 0:
        return []

    message_type, nibble_message = received_messages_list.pop(0)

    receive_dictionary = get_receive_dictionary_from_socket(socket)
    if message_type == 1:
        message = nibbles_to_8_bit_data(nibble_message)
    else:
        if message_type == 2:  # compressed 9 bit data
            compressed_message = nibbles_to_9_bit_data(nibble_message)
        elif message_type == 3:  # compressed 10 bit data
            compressed_message = nibbles_to_10_bit_data(nibble_message)
        elif message_type == 4:  # compressed 11 bit data
            compressed_message = nibbles_to_11_bit_data(nibble_message)
        elif message_type == 5:  # compressed 12 bit data
            compressed_message = nibbles_to_12_bit_data(nibble_message)
        else:
            quick_print("Error: invalid message type in receive_message: " + str(message_type))
            return []
        message = decompress_lzw(compressed_message, receive_dictionary)

    return message


# receive buffer format [type, num_to_receive, data[]]
# The socket receives in a serial fashion. We know the length of each buffer before we receive it
# either through a pre-known size, such as the header being 4 bytes, or by sent information, like
# the message size contained in a header
# type = HEADER or DATA
def read_header(header):
    message_type = header[0]
    message_length = nibbles_to_9_bit_data(header[1:])[0]
    return message_type, message_length

def physically_receive_buffer(socket):
    if wait_for_receive_signal(socket) == False:
        return

    data_transfer_area = get_data_transfer_area_from_socket(socket)
    status = get_receive_status_from_socket(socket)

    if get_message_type_from_status(status) == HEADER:  # need to receive header first
        recv_buffer = get_receive_buffer_from_status(status)
        read_nibble_buffer(4, recv_buffer, data_transfer_area, get_blocking_from_socket(socket))
        header = recv_buffer
        if len(recv_buffer) < 4:
            return
        #quick_print("Received header " + str(get_socket_id(socket)))
        message_type, nibble_message_length = read_header(header)
        set_recv_buffer_status_for_socket(socket, message_type, nibble_message_length, [])

    status = get_receive_status_from_socket(socket)
    nibble_message_length = get_message_length_from_status(status)
    nibble_message = get_receive_buffer_from_status(status)

    read_nibble_buffer(nibble_message_length, nibble_message, data_transfer_area, get_blocking_from_socket(socket))
    if nibble_message_length == len(nibble_message):
        #quick_print("Received message" + str(get_socket_id(socket)))
        received_messages_list = get_recieved_messages_list(socket)
        message_type = get_message_type_from_status(status)
        received_messages_list.append((message_type, nibble_message))
        set_recv_buffer_status_for_socket(socket, HEADER, 4, [])
        set_signal_to_done_receiving(socket)

