from __builtins__ import *

num_to_char = {32: " ", 33: "!", 35: "#", 36: "$", 37: "%", 38: "&", 39: "'", 40: "(", 41: ")", 42: "*", 43: "+",
               44: ",", 45: "-", 46: ".", 47: "/", 48: "0", 49: "1", 50: "2", 51: "3", 52: "4", 53: "5", 54: "6",
               55: "7", 56: "8", 57: "9", 58: ":", 59: ";", 60: "<", 61: "=", 62: ">", 63: "?", 64: "@", 65: "A",
               66: "B", 67: "C", 68: "D", 69: "E", 70: "F", 71: "G", 72: "H", 73: "I", 74: "J", 75: "K", 76: "L",
               77: "M", 78: "N", 79: "O", 80: "P", 81: "Q", 82: "R", 83: "S", 84: "T", 85: "U", 86: "V", 87: "W",
               88: "X", 89: "Y", 90: "Z", 91: "[", 93: "]", 94: "^", 95: "_", 96: "`", 97: "a", 98: "b", 99: "c",
               100: "d", 101: "e", 102: "f", 103: "g", 104: "h", 105: "i", 106: "j", 107: "k", 108: "l", 109: "m",
               110: "n", 111: "o", 112: "p", 113: "q", 114: "r", 115: "s", 116: "t", 117: "u", 118: "v", 119: "w",
               120: "x", 121: "y", 122: "z", 123: "{", 124: "|", 125: "}", 126: "~"}

char_to_num = {" ": 32, "!": 33, "#": 35, "$": 36, "%": 37, "&": 38, "'": 39, "(": 40, ")": 41, "*": 42, "+": 43,
               ",": 44, "-": 45, ".": 46, "/": 47, "0": 48, "1": 49, "2": 50, "3": 51, "4": 52, "5": 53, "6": 54,
               "7": 55, "8": 56, "9": 57, ":": 58, ";": 59, "<": 60, "=": 61, ">": 62, "?": 63, "@": 64, "A": 65,
               "B": 66, "C": 67, "D": 68, "E": 69, "F": 70, "G": 71, "H": 72, "I": 73, "J": 74, "K": 75, "L": 76,
               "M": 77, "N": 78, "O": 79, "P": 80, "Q": 81, "R": 82, "S": 83, "T": 84, "U": 85, "V": 86, "W": 87,
               "X": 88, "Y": 89, "Z": 90, "[": 91, "]": 93, "^": 94, "_": 95, "`": 96, "a": 97, "b": 98, "c": 99,
               "d": 100, "e": 101, "f": 102, "g": 103, "h": 104, "i": 105, "j": 106, "k": 107, "l": 108, "m": 109,
               "n": 110, "o": 111, "p": 112, "q": 113, "r": 114, "s": 115, "t": 116, "u": 117, "v": 118, "w": 119,
               "x": 120, "y": 121, "z": 122, "{": 123, "|": 124, "}": 125, "~": 126, "’": 39}  # ’ sure looks like '


def str_to_number_list(string):
    rval = []
    for char in string:
        if char in char_to_num:
            rval.append(char_to_num[char])
        else:
            rval.append(char_to_num[" "])
    return rval


def number_list_to_str(list):
    rval = ""
    for num in list:
        if num in num_to_char:
            rval += num_to_char[num]
        else:
            rval += num_to_char[32]
    return rval


def big_endian_nibbles(value, num_nibbles):
    big_endian = []
    for i in range(num_nibbles):
        big_endian.insert(0, value % 8)
        value //= 8
    return big_endian


def append_with_2_bit_in_msb(nibble_buf, value, bit_depth):
    #  [xx1][bit_depth//3  nibbles...]      bit_depth % 3 = 1,
    #  [xx1][bit_depth//3  nibbles...][1xx] bit_depth % 3 = 2
    if bit_depth % 3 == 0:
        quick_print("Error: bit misalignment shouldn't happen with bit_depths divisible by 3")
        return []

    if bit_depth % 3 == 1:
        bit_shift_mult = 1
        num_nibbles = bit_depth//3 + 1
    else:  # bit_depth % 3 == 2:
        bit_shift_mult = 4
        num_nibbles = bit_depth // 3 + 2

    value *= bit_shift_mult
    big_endian = big_endian_nibbles(value, num_nibbles)

    nibble_buf[len(nibble_buf) - 1] += big_endian.pop(0)
    while len(big_endian) > 0:
        nibble_buf.append(big_endian.pop(0))

    bits_in_msb = (2 + bit_depth) % 3
    return bits_in_msb


def append_with_1_bit_in_msb(nibble_buf, value, bit_depth):
    #  [x11][bit_depth//3 - 1 nibbles...][11x] bit_depth % 3 = 1
    #  [x11][bit_depth//3     nibbles...]      bit_depth % 3 = 2
    if bit_depth % 3 == 0:
        quick_print("Error: bit misalignment shouldn't happen with bit_depths divisible by 3")
        return []

    if bit_depth % 3 == 1:
        bit_shift_mult = 2
        num_nibbles = bit_depth // 3 + 1
    else:  # bit_depth % 3 == 2:
        bit_shift_mult = 1
        num_nibbles = bit_depth // 3 + 1

    value *= bit_shift_mult
    big_endian = big_endian_nibbles(value, num_nibbles)

    nibble_buf[len(nibble_buf) - 1] += big_endian.pop(0)
    while len(big_endian) > 0:
        nibble_buf.append(big_endian.pop(0))

    bits_in_msb = (1 + bit_depth) % 3
    return bits_in_msb


def append_with_0_bit_in_msb(nibble_buf, value, bit_depth):
    #  [bit_depth//3 ...][1xx] bit_depth % 3 = 1
    #  [bit_depth//3 ...][11x] bit_depth % 3 = 2
    if bit_depth % 3 == 0:
        quick_print("Error: bit misalignment shouldn't happen with bit_depths divisible by 3")
        return []

    if bit_depth % 3 == 1:
        bit_shift_mult = 4
        num_nibbles = bit_depth // 3 + 1
    else:  # bit_depth % 3 == 2:
        bit_shift_mult = 2
        num_nibbles = bit_depth // 3 + 1

    value *= bit_shift_mult
    big_endian = big_endian_nibbles(value, num_nibbles)

    while len(big_endian) > 0:
        nibble_buf.append(big_endian.pop(0))

    bits_in_msb = bit_depth % 3
    return bits_in_msb


def convert_12_bit_data_to_nibbles(data):
    nibble_buf = []
    for value in data:
        if value > 4095:
            quick_print("Error: data higher than 12 bits sent to convert_9_bit_data_to_nibbles")
        nibble_buf.append(value//512)  # data >> 9
        value = value % 512  # data & 0x1FF
        nibble_buf.append(value // 64)  # data >> 6
        value = value % 64  # data & 0x03F
        nibble_buf.append(value // 8)  # data >> 3
        value = value % 8  # data & 0x007
        nibble_buf.append(value)
    return nibble_buf


def convert_11_bit_data_to_nibbles(data):
    nibble_buf = []
    bits_in_msb = 0
    for value in data:
        if bits_in_msb == 0:
            bits_in_msb = append_with_0_bit_in_msb(nibble_buf, value, 11)
        elif bits_in_msb == 1:
            bits_in_msb = append_with_1_bit_in_msb(nibble_buf, value, 11)
        elif bits_in_msb == 2:
            bits_in_msb = append_with_2_bit_in_msb(nibble_buf, value, 11)
    return nibble_buf


def convert_10_bit_data_to_nibbles(data):
    nibble_buf = []
    bits_in_msb = 0
    for value in data:
        if bits_in_msb == 0:
            bits_in_msb = append_with_0_bit_in_msb(nibble_buf, value, 10)
        elif bits_in_msb == 1:
            bits_in_msb = append_with_1_bit_in_msb(nibble_buf, value, 10)
        elif bits_in_msb == 2:
            bits_in_msb = append_with_2_bit_in_msb(nibble_buf, value, 10)
    return nibble_buf


def convert_9_bit_data_to_nibbles(data):
    nibble_buf = []
    for value in data:
        if value > 511:
            quick_print("Error: data higher than 9 bits sent to convert_9_bit_data_to_nibbles")
        nibble_buf.append(value // 64)  # data >> 6
        value = value % 64  # data & 0x03F
        nibble_buf.append(value // 8)  # data >> 3
        value = value % 8  # data & 0x007
        nibble_buf.append(value)
    return nibble_buf


def convert_8_bit_data_to_nibbles(data):
    nibble_buf = []
    bits_in_msb = 0
    for value in data:
        if bits_in_msb == 0:
            bits_in_msb = append_with_0_bit_in_msb(nibble_buf, value, 8)
        elif bits_in_msb == 1:
            bits_in_msb = append_with_1_bit_in_msb(nibble_buf, value, 8)
        elif bits_in_msb == 2:
            bits_in_msb = append_with_2_bit_in_msb(nibble_buf, value, 8)
    return nibble_buf


def nibbles_to_12_bit_data(nibbles):
    data = []
    while len(nibbles) >= 4:
        # Packed in big-endian notation
        # (nibbles[0] << 9) + (nibbles[1] << 6) + (nibbles[2] << 3) + nibbles[3]
        value = (nibbles.pop(0) * 512) + (nibbles.pop(0) * 64) + (nibbles.pop(0) * 8) + nibbles.pop(0)
        data.append(value)
        if len(nibbles) == 1 or len(nibbles) == 2 or len(nibbles) == 3:
            quick_print("Error: invalid nibble_message length for intended 12 bit depth")
            return data
    return data


def nibbles_to_11_bit_data(nibbles):
    data = []
    bits_left_in_msb = 0
    while len(nibbles) >= 4:
            if bits_left_in_msb == 0:
                # Packed in big-endian notation
                # (nibbles[0] << 8) + (nibbles[1] << 5) + (nibbles[2] << 2) + (nibbles[3] >> 1)
                value = nibbles.pop(0) * 256 + nibbles.pop(0) * 32 + nibbles.pop(0) * 4 + nibbles[0] // 2
                data.append(value)
                bits_left_in_msb = 1

            elif bits_left_in_msb == 1:
                # Packed in big-endian notation
                # ((nibbles[0] & 1) << 10) + (nibbles[1] << 7) + (nibbles[2] << 4) + (nibbles[3] << 1) + (nibbles[4] >> 2)
                value = (nibbles.pop(0) % 2) * 1024 + nibbles.pop(0) * 128 + nibbles.pop(0) * 16 + nibbles.pop(0) * 2 + nibbles[0] // 4
                data.append(value)
                bits_left_in_msb = 2

            elif bits_left_in_msb == 2:
                # Packed in big-endian notation
                # ((nibbles[0] & 3) << 9) + (nibbles[1] << 6) + (nibbles[2] << 3) + nibbles[3]
                value = (nibbles.pop(0) % 4) * 512 + nibbles.pop(0) * 64 + nibbles.pop(0) * 8 + nibbles.pop(0)
                data.append(value)
                bits_left_in_msb = 0

            if len(nibbles) == 2 or len(nibbles) == 3:
                quick_print("Error: invalid nibble_message length for intended 11 bit depth")
                return data
    return data


def nibbles_to_10_bit_data(nibbles):
    data = []
    bits_left_in_msb = 0
    while len(nibbles) >= 4:
        if bits_left_in_msb == 0:
            # Packed in big-endian notation
            # (nibbles[0] << 7) + (nibbles[1] << 4) + (nibbles[2] << 1) + (nibbles[3] >> 2)
            value = nibbles.pop(0) * 128 + nibbles.pop(0) * 16 + nibbles.pop(0) * 2 + nibbles[0] // 4
            data.append(value)
            bits_left_in_msb = 2

        elif bits_left_in_msb == 1:
            # Packed in big-endian notation
            # ((nibbles[0] & 1) << 9) + (nibbles[1] << 6) + (nibbles[2] << 3) + nibbles[3]
            value = (nibbles.pop(0) % 2) * 512 + nibbles.pop(0) * 64 + nibbles.pop(0) * 8 + nibbles.pop(0)
            data.append(value)
            bits_left_in_msb = 0

        elif bits_left_in_msb == 2:
            # Packed in big-endian notation
            # ((nibbles[0] & 3) << 8) + (nibbles[1] << 5) + (nibbles[2] << 2) + (nibbles[3] >> 1)
            value = (nibbles.pop(0) % 4) * 256 + nibbles.pop(0) * 32 + nibbles.pop(0) * 4 + nibbles[0] // 2
            data.append(value)
            bits_left_in_msb = 1

        if len(nibbles) == 2 or len(nibbles) == 3:
            quick_print("Error: invalid nibble_message length for intended 10 bit depth")
            return data
    return data


def nibbles_to_9_bit_data(nibbles):
    data = []
    while len(nibbles) >= 3:
        # Packed in big-endian notation
        # (nibbles[0] << 6) + (nibbles[1] << 3) + (nibbles[2])
        value = (nibbles.pop(0) * 64) + (nibbles.pop(0) * 8) + nibbles.pop(0)
        data.append(value)
        if len(nibbles) == 1 or len(nibbles) == 2:
            quick_print("Error: invalid nibble_message length for intended 9 bit depth")
            return data
    return data


def nibbles_to_8_bit_data(nibbles):
    data = []
    bits_left_in_msb = 0
    while len(nibbles) >= 3:
        if len(nibbles) >= 3 and (bits_left_in_msb == 0 or bits_left_in_msb == 2):
            if bits_left_in_msb == 0:
                # Packed in big-endian notation
                # (nibbles[0] << 5) + (nibbles[1] << 2) + (nibbles[2] >> 1)
                value = nibbles.pop(0) * 32 + nibbles.pop(0) * 4 + nibbles[0] // 2
                data.append(value)
                bits_left_in_msb = 1
            else:  # bits_left_in_msb == 2
                # Packed in big-endian notation
                # ((nibbles[0] & 3) << 6) + (nibbles[1] << 3) + nibbles[2]
                value = (nibbles.pop(0) % 4) * 64 + nibbles.pop(0) * 8 + nibbles.pop(0)
                data.append(value)
                bits_left_in_msb = 0
        if len(nibbles) >= 4 and bits_left_in_msb == 1:
            # Packed in big-endian notation
            # ((nibbles[0] & 1) << 7) + (nibbles[1] << 4) + (nibbles[2] << 1) + (nibbles[3] >> 2)
            value = (nibbles.pop(0) % 2) * 128 + nibbles.pop(0) * 16 + nibbles.pop(0) * 2 + nibbles[0] // 4
            data.append(value)
            bits_left_in_msb = 2
        if len(nibbles) == 2 or (len(nibbles) == 4 and bits_left_in_msb != 1):
            quick_print("Error: invalid nibble_message length for intended bit depth")
            return data
    return data


def create_send_dictionary():
    dictionary = {}
    for i in range(256):
        dictionary[i] = i
    drone_send_next_code = 256
    return [dictionary, drone_send_next_code]


def compress_lzw(uncompressed_bytes, send_dictionary):
    # send_dictionary = [dictionary, next_code]
    dictionary = send_dictionary[0]
    next_code = send_dictionary[1]
    result = []
    w = ""
    for byte in uncompressed_bytes:
        # Convert the integer byte to a bytes object for dictionary key
        c = byte
        if w == "":
            wc = c
        else:
            wc = w, c
        if wc in dictionary:
            w = wc
        else:
            result.append(dictionary[w])
            # Add wc to the dictionary
            if next_code < 4096:  # Max dictionary size
                dictionary[wc] = next_code
                next_code += 1
            w = c
    if w != "":
        result.append(dictionary[w])
    send_dictionary[0] = dictionary
    send_dictionary[1] = next_code
    return result


def create_receive_dictionary():
    dictionary = {}
    for i in range(256):
        dictionary[i] = [i]
    recv_next_code = 256
    return [dictionary, recv_next_code]


def decompress_lzw(compressed_codes, receive_dictionary):
    dictionary = receive_dictionary[0]
    next_code = receive_dictionary[1]
    if len(compressed_codes) == 0:
        return []
    w_code = compressed_codes[0]
    w = dictionary[w_code]
    result = []
    for num in w:
        result.append(num)
    for code in compressed_codes[1:]:
        if code in dictionary:
            entry = []
            code_val = dictionary[code]
            for num in code_val:
                entry.append(num)
        else:
            # Handle the special case where the new entry is w + first_char_of_w
            quick_print("SPECIAL CASE")
            # entry = w + bytes([w[0]])
            entry = []
            for num in w:
                entry.append(num)
            entry.append(w[0])
        for num in entry:
            result.append(num)
        # Add new entry to the dictionary
        if next_code < 4096:  # Max dictionary size
            next_code_val = []
            for num in w:
                next_code_val.append(num)
            next_code_val.append(entry[0])
            dictionary[next_code] = next_code_val
            next_code += 1
        w = []
        for num in entry:
            w.append(num)
    receive_dictionary[0] = dictionary
    receive_dictionary[1] = next_code
    return result

