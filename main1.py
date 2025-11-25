import torch # 
import cv2
import torchvision
import torchvision.transforms as T
import os
import json
import tkinter as tk
from tkinter import simpledialog, messagebox

model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
model.eval()

COCO_INSTANCE_CATEGORY_NAMES = [ 
    '__background__', 'person', 'bicycle', 'car', 'motorcycle', 'bus', 'truck'
]

def detect_vehicles_faster_rcnn(image_path, model, device, confidence_threshold=0.5, lane_label=None): 
    if not os.path.exists(image_path):
        print(f'Image not found: {image_path}')
        return 0, {}

    img = cv2.imread(image_path)
    if img is None:
        print(f'Error reading image: {image_path}') 
        return 0, {}

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    transform = T.Compose([T.ToTensor()])
    img_tensor = transform(img_rgb).unsqueeze(0).to(device)

    with torch.no_grad():
        predictions = model(img_tensor)[0]

    vehicle_count = 0
    vehicle_types = {}
    for label, score, box in zip(predictions['labels'], predictions['scores'], predictions['boxes']):
        if score > confidence_threshold and label < len(COCO_INSTANCE_CATEGORY_NAMES) and COCO_INSTANCE_CATEGORY_NAMES[label] in ['car', 'truck', 'bus', 'motorcycle']:
            vehicle_type = COCO_INSTANCE_CATEGORY_NAMES[label]
            vehicle_count += 1
            vehicle_types[vehicle_type] = vehicle_types.get(vehicle_type, 0) + 1

            box = box.to(torch.int64).cpu().numpy()
            cv2.rectangle(img, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
            cv2.putText(img, f"{vehicle_type}: {score:.2f}", (box[0], box[1] - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    # Add lane label and count
    cv2.putText(img, f'Vehicle Count: {vehicle_count}', (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    if lane_label:
        cv2.putText(img, f'{lane_label}', (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

    # Resize to fixed output window size
    output_size = (800, 600)
    img_resized = cv2.resize(img, output_size)
    cv2.imshow("Detected Vehicles", img_resized)
    #waiting to destroy the image window
    cv2.waitKey(5000)
    cv2.destroyAllWindows()

    return vehicle_count, vehicle_types

def load_image_paths_from_json(json_file, dataset_key):
    with open(json_file, 'r') as f:
        data = json.load(f)
        return data.get(dataset_key, [])

def select_dataset_tkinter(datasets):
    root = tk.Tk()
    root.withdraw()
    dataset_names = list(datasets.keys())
    dataset_choice = simpledialog.askinteger("Select Dataset", 
                                             f"Enter a number (1-{len(dataset_names)}) for the dataset:",
                                             minvalue=1, maxvalue=len(dataset_names))
    if dataset_choice is None:
        messagebox.showerror("Error", "No dataset selected.")
        root.destroy()
        exit()

    selected_dataset_key = dataset_names[dataset_choice - 1]
    messagebox.showinfo("Dataset Selected", f"Selected Dataset: {selected_dataset_key}") 
    root.destroy()
    return selected_dataset_key

def assign_lanes_dynamically(vehicle_counts):
    lane_assignment = {}
    for i, (image_path, data) in enumerate(vehicle_counts.items(), start=1): 
        lane_name = f"lane{i}"
        lane_assignment[lane_name] = {"image_path": image_path, "data": data}
    return lane_assignment


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)  # Set device to GPU if available, else CPU and move model

json_file_path = 'D:\\sem8\\images.json'  # Path to JSON file containing datasets
with open(json_file_path, 'r') as f:
    datasets = json.load(f)  # Load datasets from JSON file

selected_dataset_key = select_dataset_tkinter(datasets)  # Prompt user to select dataset
image_paths = load_image_paths_from_json(json_file_path, selected_dataset_key)  # Load image paths

vehicle_counts = {}  # Dictionary to store vehicle counts and types per image
print(f"\nProcessing images in dataset '{selected_dataset_key}':")
for i, image_path in enumerate(image_paths):
    lane_label = f"Lane {i + 1}"  # Label lanes sequentially
    vehicle_count, vehicle_types = detect_vehicles_faster_rcnn(image_path, model, device, lane_label=lane_label)
    vehicle_counts[image_path] = {'count': vehicle_count, 'types': vehicle_types}
    print(f'{lane_label}: {image_path} with {vehicle_count} vehicles: {vehicle_types}')

lane_assignment = assign_lanes_dynamically(vehicle_counts)  # Assign lanes dynamically
output_json_path = f'D:\\sem8\\count.json'

if os.path.exists(output_json_path):
    with open(output_json_path, 'r') as f:
        existing_data = json.load(f) if os.stat(output_json_path).st_size > 0 else {}
    existing_data[selected_dataset_key] = lane_assignment
    with open(output_json_path, 'w') as f:
        json.dump(existing_data, f, indent=4)
    print(f'\nLane assignments updated in: {output_json_path}')
else:
    output_data = {selected_dataset_key: lane_assignment}
    with open(output_json_path, 'w') as f:
        json.dump(output_data, f, indent=4)
    print(f'\nLane assignments saved to: {output_json_path}')
