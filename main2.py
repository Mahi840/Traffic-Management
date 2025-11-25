# Import tkinter for GUI components
import tkinter as tk
# Import PIL modules for image handling in tkinter
from PIL import Image, ImageTk
# Import json for reading and writing JSON files
import json
# Import os for file path and existence checks
import os

# Read vehicle counts from JSON file for a given dataset number
def read_vehicle_counts(dataset_number):
    global vehicle_counts
    dataset_key = f"traffic_{dataset_number}"

    if os.path.exists("count.json"):
        with open("count.json", "r") as file:
            data = json.load(file)
            traffic_data = data.get(dataset_key, {})

            # Update vehicle counts for each lane
            for lane, lane_data in traffic_data.items():
                count = lane_data['data'].get('count', 0)
                vehicle_counts[lane] = count

def calculate_waiting_times():
    global waiting_times, waiting_seconds
    sorted_lanes = sorted(vehicle_counts.items(), key=lambda item: item[1], reverse=True)
    waiting_times = {}
    waiting_seconds = {}

    if not sorted_lanes:
        return

    # First lane
    first_lane = sorted_lanes[0][0]
    first_wait = 1 if vehicle_counts[first_lane] > 0 else 0
    waiting_times[first_lane] = f"{first_wait} second" if first_wait > 0 else "🚫"
    waiting_seconds[first_lane] = first_wait + 2 

    # Remaining lanes
    for i in range(1, len(sorted_lanes)):
        lane = sorted_lanes[i][0]
        if vehicle_counts[lane] == 0:
            waiting_times[lane] = "🚫"
            waiting_seconds[lane] = 0
        else:
            prev_lane = sorted_lanes[i - 1][0]
            green_time_prev = vehicle_counts[prev_lane]
            wait_time = waiting_seconds[prev_lane] + green_time_prev + 2 
            waiting_times[lane] = f"{wait_time} seconds"
            waiting_seconds[lane] = wait_time


def update_waiting_timers():
    for lane in vehicle_counts:
        if lane == current_lane or lane in completed_lanes:
            continue
        if waiting_seconds.get(lane, 0) > 0:
            waiting_seconds[lane] -= 1
            wait = waiting_seconds[lane]
            waiting_times[lane] = f"{wait} seconds" if wait > 0 else "🚫"
            count_labels[lane].config(
                text=f"{vehicle_counts[lane]} vehicles\n{waiting_times[lane]}",
                fg='black'
            )
    root.after(1000, update_waiting_timers)

def change_traffic_lights():
    global current_lane, lane_order, current_index

    lights[current_lane] = "red"
    labels[current_lane].config(image=red_img)

    current_index = (current_index + 1) % len(lane_order)
    next_lane = lane_order[current_index]

    if next_lane in completed_lanes:
        root.after(1000, change_traffic_lights)
        return

    lights[next_lane] = "yellow"
    labels[next_lane].config(image=yellow_img)
    root.after(1000, turn_green, next_lane)

def turn_green(lane):
    global current_lane
    lights[lane] = "green"
    labels[lane].config(image=green_img)

    green_signal_timing = vehicle_counts[lane]

    count_labels[lane].config(text=f"{green_signal_timing} seconds", fg='green')
    countdown(green_signal_timing, lane)

    current_lane = lane

def countdown(seconds, lane):
    if seconds > 0:
        count_labels[lane].config(text=f"{seconds} seconds", fg='green')
        vehicle_counts[lane] = seconds
        root.after(1000, countdown, seconds - 1, lane)
    else:
        lights[lane] = "red"
        labels[lane].config(image=red_img)
        count_labels[lane].config(text="0 seconds", fg='black')

        completed_lanes.add(lane)

        if len(completed_lanes) == len(vehicle_counts):
            root.after(3000, root.destroy)
        else:
            root.after(1000, change_traffic_lights)

def choose_dataset():
    global dataset_number
    dataset_number = int(dataset_entry.get())
    read_vehicle_counts(dataset_number)
    calculate_waiting_times()
    update_display()

def update_display():
    update_waiting_labels()
    lane_order.clear()
    lane_order.extend(sorted(vehicle_counts, key=vehicle_counts.get, reverse=True))
    update_total_label()
    root.after(1000, change_traffic_lights)
    update_waiting_timers()

def update_waiting_labels(skip_lane=None):
    for lane in vehicle_counts:
        if lane == skip_lane:
            continue
        count_labels[lane].config(
            text=f"{vehicle_counts[lane]} vehicles\n{waiting_times.get(lane, '🚫')}",
            fg='black'
        )

def update_total_label():
    total = sum(vehicle_counts.values())
    total_label.config(text=f"Total Vehicles: {total}", fg="blue", font=("Arial", 12, "bold"))

# GUI Setup
root = tk.Tk()
root.title("Smart Traffic Light Simulation")

green_img = ImageTk.PhotoImage(Image.open("D:/sem8/signal/green.png"))
red_img = ImageTk.PhotoImage(Image.open("D:/sem8/signal/red.png"))
yellow_img = ImageTk.PhotoImage(Image.open("D:/sem8/signal/yellow.png"))

lights = {
    "lane1": "red",
    "lane2": "red",
    "lane3": "red",
    "lane4": "red"
}

vehicle_counts = {
    "lane1": 0,
    "lane2": 0,
    "lane3": 0,
    "lane4": 0
}

waiting_times = {}
waiting_seconds = {}
lanes = list(lights.keys())
current_lane = "lane1"
current_index = -1
lane_order = []
completed_lanes = set()

# Dataset Selection Frame
dataset_frame = tk.Frame(root, padx=20, pady=10)
dataset_frame.grid(row=0, column=0, columnspan=4)

dataset_label = tk.Label(dataset_frame, text="Enter Dataset Number:")
dataset_label.pack(side=tk.LEFT)

dataset_entry = tk.Entry(dataset_frame)
dataset_entry.pack(side=tk.LEFT)

choose_button = tk.Button(dataset_frame, text="Enter", command=choose_dataset)
choose_button.pack(side=tk.LEFT)

# Total Vehicle Count Display
total_label = tk.Label(root, text="Total Vehicles: 0")
total_label.grid(row=2, column=0, columnspan=4)

# Signal Display Frames
labels = {}
count_labels = {}

for i, lane in enumerate(lights):
    frame = tk.Frame(root, padx=20, pady=10)
    frame.grid(row=1, column=i)

    lane_label = tk.Label(frame, text=lane.capitalize())
    lane_label.pack()

    label = tk.Label(frame, image=red_img)
    label.pack()

    count_label = tk.Label(frame, text="0 vehicles\n🚫", fg='black')
    count_label.pack()

    labels[lane] = label
    count_labels[lane] = count_label

root.mainloop()
