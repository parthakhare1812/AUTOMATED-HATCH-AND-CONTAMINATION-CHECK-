import torch
import serial # To talk to the Arduino/Servo hatch

# Load model trained on PET, HDPE, Aluminum, Tin, and 'Contamination'
model = torch.hub.load('ultralytics/yolov5', 'custom', path='models/smart_bin_v1.pt')
arduino = serial.Serial('/dev/ttyUSB0', 9600) # Connection to motor controller

def sort_waste(frame):
    results = model(frame)
    detections = results.pandas().xyxy[0]

    # CHECK FOR CONTAMINATION FIRST
    # If the model detects 'liquid', 'food_waste', or 'grease_stain'
    if not detections.query("name == 'liquid' or name == 'food'").empty:
        trigger_rejection("CONTAMINATED: Please empty liquid/food before recycling.")
        return

    # SORTING LOGIC
    if not detections.empty:
        top_item = detections.iloc[0]['name']
        
        if top_item == 'pet_plastic':
            arduino.write(b'OPEN_HATCH_1')
        elif top_item == 'hdpe_plastic':
            arduino.write(b'OPEN_HATCH_2')
        elif top_item == 'aluminum_can':
            arduino.write(b'OPEN_HATCH_3')
        else:
            arduino.write(b'OPEN_LANDFILL')

def trigger_rejection(message):
    print(message)
    # Display message on bin's LCD screen