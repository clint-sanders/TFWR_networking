from __builtins__ import *

entity_to_value = {
    (None, Grounds.Soil): 0,
    (None, Grounds.Grassland): 0,
    (Entities.Grass, Grounds.Grassland): 1,
    (Entities.Grass, Grounds.Soil): 1,
    (Entities.Bush, Grounds.Grassland): 2,
    (Entities.Tree, Grounds.Grassland): 3,
    (Entities.Bush, Grounds.Soil): 4,
    (Entities.Tree, Grounds.Soil): 5,
    (Entities.Carrot, Grounds.Soil): 6,
    (Entities.Pumpkin, Grounds.Soil): 7,
    (Entities.Dead_Pumpkin, Grounds.Soil): 7,


}

value_to_entity = {
    0: (None, Grounds.Soil),
    1: (Entities.Grass, Grounds.Grassland),
    2: (Entities.Bush, Grounds.Grassland),
    3: (Entities.Tree, Grounds.Grassland),
    4: (Entities.Bush, Grounds.Soil),
    5: (Entities.Tree, Grounds.Soil),
    6: (Entities.Carrot, Grounds.Soil),
    7: (Entities.Pumpkin, Grounds.Soil)

}

WRITING_FLAG = 1
READING_FLAG = 0
TIME_OUT = 1  # non-blocking socket timeout wait-time, in seconds


def move_to(point):
    x = point[0]
    y = point[1]
    x_loc = get_pos_x()
    y_loc = get_pos_y()
    size = get_world_size()
    xDir = East
    yDir = North

    if abs(x_loc - x) < size / 2:
        if x_loc > x:
            xDir = West
        else:
            xDir = East
    else:
        if (x_loc > x):
            xDir = East
        else:
            xDir = West

    if abs(y_loc - y) < size / 2:
        if y_loc > y:
            yDir = South
        else:
            yDir = North
    else:
        if y_loc > y:
            yDir = North
        else:
            yDir = South

    while x_loc != x:
        rval = move(xDir)
        if rval == False:
            return False
        x_loc = get_pos_x()

    while y_loc != y:
        rval = move(yDir)
        if rval == False:
            return False
        y_loc = get_pos_y()
    return True


def get_acknowledgement_point(data_transfer_area):
    return data_transfer_area[0]


def get_data_points(data_transfer_area):
    return data_transfer_area[1]


def plant_entity(entity_ground_type_tuple):
    entity, ground_type = entity_ground_type_tuple

    if get_ground_type() != ground_type:
        till()
        if entity != None and entity != Entities.Grass:
            plant(entity)
    else:
        if get_entity_type() == Entities.Pumpkin:
            # This prevents full-grown pumpkins in newly written data, which can chain together and all get harvested
            # when only one should be while writing
            harvest()
        if get_entity_type() != entity:
            if get_entity_type() != None:
                harvest()
            if entity != None and entity != Entities.Grass:
                plant(entity)

    if get_entity_type() != entity:
        if get_entity_type() == Entities.Dead_Pumpkin and entity == Entities.Pumpkin:
            return
        quick_print("Error in plant_entity: " + entity)


def set_writing_flag(acknowledgment_point):
    move_to(acknowledgment_point)
    write_nibble(WRITING_FLAG)


def set_reading_flag(acknowledgment_point):
    move_to(acknowledgment_point)
    write_nibble(READING_FLAG)


def wait_for_writing_flag(acknowledgement_point, blocking):
    global TIME_OUT
    return wait_for_flag(acknowledgement_point, blocking, WRITING_FLAG, TIME_OUT)


def wait_for_reading_flag(acknowledgement_point, blocking):
    global TIME_OUT
    return wait_for_flag(acknowledgement_point, blocking, READING_FLAG, TIME_OUT)


def wait_for_flag(acknowledgement_point, blocking, flag_to_wait_for, time_out):
    move_to(acknowledgement_point)
    start_time = get_time()
    flag = read_nibble()
    while flag != flag_to_wait_for:
        if blocking == False:
            waiting_time = get_time() - start_time
            if waiting_time > time_out:
                return False
        flag = read_nibble()
    return True


def write_nibble(value):
    global value_to_entity
    plant_entity(value_to_entity[value])


def read_nibble():
    global entity_to_value
    return entity_to_value[get_entity_type(), get_ground_type()]


def write_nibble_buffer(nibble_buffer, data_transfer_area, blocking):
    acknowledgement_point = get_acknowledgement_point(data_transfer_area)
    data_points = get_data_points(data_transfer_area)
    window_size = len(data_points)

    if wait_for_writing_flag(acknowledgement_point, blocking) == False:
        return False

    while len(nibble_buffer) > 0:
        if len(nibble_buffer) <= window_size:
            for index in range(len(nibble_buffer)):
                move_to(data_points[index])
                write_nibble(nibble_buffer.pop(0))
        else:
            for index in range(window_size):
                move_to(data_points[index])
                write_nibble(nibble_buffer.pop(0))

            set_reading_flag(acknowledgement_point)
            if wait_for_writing_flag(acknowledgement_point, blocking) == False:
                return False

    set_reading_flag(acknowledgement_point)
    return True


def read_nibble_buffer(num_to_receive, data, data_transfer_area, blocking):
    acknowledgement_point = get_acknowledgement_point(data_transfer_area)
    data_points = get_data_points(data_transfer_area)
    window_size = len(data_points)
    index = 0

    while len(data) < num_to_receive:
        if(wait_for_reading_flag(acknowledgement_point, blocking) == False):
            return
        while index < window_size:
            move_to(data_points[index])
            data.append(read_nibble())
            index += 1

            if len(data) == num_to_receive:
                set_writing_flag(acknowledgement_point)
                return

        set_writing_flag(acknowledgement_point)
        index = 0


