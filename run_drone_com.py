from __builtins__ import *

def get_sim_unlocks():
    unlocks = {}
    for unlock in Unlocks:
        unlocks[unlock] = num_unlocked(unlock)
    unlocks[Unlocks.Expand] = 7
    return unlocks


def all_sim_items_with_value(value):
    sim_items = {}
    for element in Items:
        sim_items[element] = value
    return sim_items


def get_sim_items():
    sim_items = all_sim_items_with_value(10000000)
    return sim_items


def append_hours_minutes_seconds(string, runtime):
    hours = runtime // 3600
    minutes = (runtime - (hours * 3600)) // 60
    seconds = (runtime - (hours * 3600) - (minutes * 60))

    if hours > 0:
        string += str(hours) + " hours, "
    if minutes > 0:
        string += str(minutes) + " minutes, "
    string += str(seconds) + " seconds"
    return string


sim_globals = {}
seed = 1
speedup = 1000
runtime = simulate("drone_com", get_sim_unlocks(), get_sim_items(), sim_globals, seed, speedup)
string = append_hours_minutes_seconds("Runtime: ", runtime)
quick_print(string)
