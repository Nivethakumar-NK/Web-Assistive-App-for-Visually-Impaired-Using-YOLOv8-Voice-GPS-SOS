from datetime import datetime
from urllib.parse import quote


def build_whatsapp_url(phone, scene_description, lat=None, lng=None):
    """
    Build WhatsApp alert URL with optional GPS location
    """
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    # Clean phone number
    phone = phone.replace(' ', '').replace('-', '')
    phone = phone.replace('+91', '').replace('+', '')
    phone = '91' + phone[-10:]

    # Build location line
    if lat and lng:
        maps_link = f"https://maps.google.com/?q={lat},{lng}"
        location_line = f"📍 Live Location: {maps_link}"
    else:
        location_line = "📍 Location: Not available"

    message = (
        f"🚨 EMERGENCY SOS ALERT!\n\n"
        f"🕐 Time: {now}\n\n"
        f"⚠ I need immediate help!\n\n"
        f"📷 Scene: {scene_description}\n\n"
        f"{location_line}\n\n"
        f"📞 Please call me immediately!\n\n"
        f"— Sent by VisionAI Assistant"
    )

    return f"https://wa.me/{phone}?text={quote(message)}"


def send_alert(contacts, scene_description, lat=None, lng=None):
    """
    Generate WhatsApp alert URLs for all emergency contacts
    Includes GPS location if provided
    """
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    results = []

    # Build location line
    if lat and lng:
        maps_link = f"https://maps.google.com/?q={lat},{lng}"
        location_line = f"📍 Live Location: {maps_link}"
    else:
        location_line = "📍 Location: Not available"

    for contact in contacts:
        try:
            # Clean phone number
            phone = contact.get('phone', '')
            phone = phone.replace(' ', '').replace('-', '')
            phone = phone.replace('+91', '').replace('+', '')
            phone = '91' + phone[-10:]

            # Build emergency message
            message = (
                f"🚨 EMERGENCY SOS ALERT!\n\n"
                f"🕐 Time: {now}\n\n"
                f"⚠ I need immediate help!\n\n"
                f"📷 Scene: {scene_description}\n\n"
                f"{location_line}\n\n"
                f"📞 Please call me immediately!\n\n"
                f"— Sent by VisionAI Assistant"
            )

            whatsapp_url = f"https://wa.me/{phone}?text={quote(message)}"

            results.append({
                'name': contact.get('name'),
                'phone': contact.get('phone'),
                'relation': contact.get('relation', ''),
                'whatsapp_url': whatsapp_url,
                'status': 'ready'
            })

            print(f"✅ WhatsApp ready for {contact.get('name')} → {phone}")

        except Exception as e:
            results.append({
                'name': contact.get('name'),
                'phone': contact.get('phone'),
                'status': 'failed',
                'message': str(e)
            })
            print(f"❌ Error for {contact.get('name')}: {e}")

    return results