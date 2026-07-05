from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from yolo_detector import detect_objects, describe_scene, count_objects, check_hazards
from sms_alert import send_alert, build_whatsapp_url
from auth import register_user, login_user, get_user, init_db
from admin import get_all_users, get_user_count, delete_user
import base64, cv2, numpy as np

app = Flask(__name__)
app.secret_key = 'visionai_secret_key_2026'
CORS(app)
init_db()

# ── SERVE HTML FILES DIRECTLY ──
@app.route('/')
def home():
    return send_from_directory('.', 'login.html')

@app.route('/login.html')
def login_page():
    return send_from_directory('.', 'login.html')

@app.route('/index.html')
def index_page():
    return send_from_directory('.', 'index.html')

@app.route('/admin.html')
def admin_page():
    return send_from_directory('.', 'admin.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'running', 'message': 'VisionAI backend is live!'})

@app.route('/auth/register', methods=['POST'])
def register():
    try:
        data = request.json
        full_name = data.get('full_name','').strip()
        email     = data.get('email','').strip()
        phone     = data.get('phone','').strip()
        password  = data.get('password','').strip()
        photo     = data.get('photo', None)
        if not full_name or not email or not phone or not password:
            return jsonify({'success': False, 'error': 'All fields are required.'}), 400
        if len(password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters.'}), 400
        if '@' not in email:
            return jsonify({'success': False, 'error': 'Invalid email address.'}), 400
        success, result = register_user(full_name, email, phone, password, photo)
        if not success:
            return jsonify({'success': False, 'error': result}), 400
        session['user_id'] = result['id']
        print(f"New user: {full_name} ({email})")
        return jsonify({'success': True, 'message': f'Welcome to VisionAI, {full_name}!', 'user': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/auth/login', methods=['POST'])
def login():
    try:
        data     = request.json
        email    = data.get('email','').strip()
        password = data.get('password','').strip()
        if not email or not password:
            return jsonify({'success': False, 'error': 'Email and password are required.'}), 400
        success, result = login_user(email, password)
        if not success:
            return jsonify({'success': False, 'error': result}), 401
        session['user_id'] = result['id']
        return jsonify({'success': True, 'message': f"Welcome back, {result['full_name']}!", 'user': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully.'})

@app.route('/auth/me', methods=['GET'])
def me():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in.'}), 401
    user = get_user(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found.'}), 404
    return jsonify({'success': True, 'user': user})

@app.route('/detect', methods=['POST'])
def detect():
    try:
        data = request.json
        img_data = base64.b64decode(data['image'].split(',')[1])
        np_arr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        objects = detect_objects(frame)
        return jsonify({'success': True, 'objects': objects, 'count': len(objects)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/describe', methods=['POST'])
def describe():
    try:
        data = request.json
        img_data = base64.b64decode(data['image'].split(',')[1])
        np_arr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        objects = detect_objects(frame)
        return jsonify({'success': True, 'description': describe_scene(objects),
                        'count': count_objects(objects), 'hazard': check_hazards(objects), 'objects': objects})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/voice-command', methods=['POST'])
def voice_command():
    try:
        data = request.json
        command = data.get('command','').lower()
        image = data.get('image', None)
        frame = None
        if image:
            img_data = base64.b64decode(image.split(',')[1])
            np_arr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        objects = []
        response_text = ''
        if any(w in command for w in ['what','see','identify','there','front','around']):
            if frame is not None:
                objects = detect_objects(frame)
                response_text = describe_scene(objects)
            else:
                response_text = 'Please start the camera first.'
        elif any(w in command for w in ['count','how many','number']):
            if frame is not None:
                objects = detect_objects(frame)
                response_text = count_objects(objects)
            else:
                response_text = 'Please start the camera first.'
        elif any(w in command for w in ['describe','scene','tell me']):
            if frame is not None:
                objects = detect_objects(frame)
                response_text = describe_scene(objects)
            else:
                response_text = 'Camera is not active.'
        elif any(w in command for w in ['safe','hazard','danger','person','people']):
            if frame is not None:
                objects = detect_objects(frame)
                response_text = check_hazards(objects)
            else:
                response_text = 'Please start the camera.'
        elif any(w in command for w in ['help','what can you']):
            response_text = "I can identify objects, count them, describe scene, navigate, check hazards, or send SOS."
        else:
            response_text = f"I heard '{command}'. Try: 'What do you see?', 'Navigate to chair', or 'Emergency'."
        return jsonify({'success': True, 'command': command, 'response': response_text, 'objects': objects})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/emergency', methods=['POST'])
def emergency():
    try:
        data = request.json
        contacts = data.get('contacts', [])
        scene_description = data.get('scene_description', 'Emergency SOS triggered.')
        lat = data.get('lat', None)
        lng = data.get('lng', None)
        if not contacts:
            return jsonify({'success': False, 'error': 'No emergency contacts provided.'}), 400
        results = send_alert(contacts, scene_description, lat=lat, lng=lng)
        ready = [r for r in results if r['status'] == 'ready']
        return jsonify({'success': True, 'message': f"Alert ready for {len(ready)} contact(s)!",
                        'whatsapp_results': results, 'sent_count': len(ready), 'location_shared': lat is not None})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ── ADMIN ROUTES ──
ADMIN_PASSWORD = 'visionai_admin_2026'

@app.route('/admin/users', methods=['GET'])
def admin_users():
    pwd = request.args.get('pwd', '')
    if pwd != ADMIN_PASSWORD:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    users = get_all_users()
    for u in users:
        u['has_photo'] = bool(u.get('photo'))
        u['photo'] = None
    return jsonify({'success': True, 'users': users, 'total': len(users)})

@app.route('/admin/delete/<int:user_id>', methods=['DELETE'])
def admin_delete(user_id):
    pwd = request.args.get('pwd', '')
    if pwd != ADMIN_PASSWORD:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    success = delete_user(user_id)
    return jsonify({'success': success})

@app.route('/admin/stats', methods=['GET'])
def admin_stats():
    pwd = request.args.get('pwd', '')
    if pwd != ADMIN_PASSWORD:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    return jsonify({'success': True, 'total_users': get_user_count()})

if __name__ == '__main__':
    print("=" * 45)
    print("  VisionAI Backend Starting...")
    print("  Open browser: http://127.0.0.1:8000")
    print("=" * 45)
    app.run(host='0.0.0.0', port=8000, debug=False, use_reloader=False)