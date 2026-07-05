from ultralytics import YOLO
import cv2

print("Loading YOLO model...")
model = YOLO('yolov8n.pt')
print("✅ YOLO model loaded!")


def detect_objects(frame):
    """
    Detect objects in a frame.
    Returns list of objects with normalized coordinates (0.0 to 1.0).
    """
    orig_h, orig_w = frame.shape[:2]

    # Run YOLO with 40% confidence threshold
    results = model(frame, conf=0.40, verbose=False)[0]

    detected = []

    for box in results.boxes:
        label      = model.names[int(box.cls)]
        confidence = float(box.conf)
        x1, y1, x2, y2 = box.xyxy[0].tolist()

        detected.append({
            'label':      label,
            'confidence': round(confidence, 2),
            'x':  round(x1 / orig_w, 4),
            'y':  round(y1 / orig_h, 4),
            'w':  round((x2 - x1) / orig_w, 4),
            'h':  round((y2 - y1) / orig_h, 4),
        })

    # Sort by confidence descending
    detected.sort(key=lambda o: o['confidence'], reverse=True)

    if detected:
        print(f"Detected {len(detected)} object(s): {[d['label'] for d in detected]}")
    else:
        print("No objects detected.")

    return detected


def describe_scene(detected):
    """Convert detected objects into natural language."""
    if not detected:
        return "I cannot see any objects in the current scene."

    counts = {}
    for obj in detected:
        counts[obj['label']] = counts.get(obj['label'], 0) + 1

    parts = []
    for label, count in counts.items():
        parts.append(f"{count} {label}{'s' if count > 1 else ''}")

    if len(parts) == 1:
        desc = f"I can see {parts[0]} in the scene."
    elif len(parts) == 2:
        desc = f"I can see {parts[0]} and {parts[1]} in the scene."
    else:
        desc = f"I can see {', '.join(parts[:-1])}, and {parts[-1]} in the scene."

    top = detected[0]
    desc += f" Most visible: {top['label']} at {int(top['confidence'] * 100)}% confidence."
    return desc


def count_objects(detected):
    """Return count summary of detected objects."""
    if not detected:
        return "No objects detected in the scene."

    counts = {}
    for obj in detected:
        counts[obj['label']] = counts.get(obj['label'], 0) + 1

    total = len(detected)
    parts = [f"{v} {k}{'s' if v > 1 else ''}" for k, v in counts.items()]
    return f"I detected {total} object{'s' if total > 1 else ''}: {', '.join(parts)}."


def check_hazards(detected):
    """Check for people or dangerous objects."""
    people  = [o for o in detected if o['label'] == 'person']
    hazards = [o for o in detected if o['label'] in
               ['knife', 'scissors', 'fire hydrant', 'stop sign']]

    if people and hazards:
        labels = ', '.join(set(o['label'] for o in hazards))
        return f"⚠ Warning! {len(people)} person detected near {labels}."
    elif people:
        n = len(people)
        return f"⚠ Alert! {n} person{'s' if n > 1 else ''} detected in the scene."
    elif hazards:
        labels = ', '.join(set(o['label'] for o in hazards))
        return f"⚠ Hazard detected: {labels}. Please be careful."
    else:
        return "✅ No people or hazards detected. Scene appears safe."