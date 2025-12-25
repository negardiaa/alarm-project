import time
import threading
from flask import Flask
import qrcode
import pygame
import socket

app = Flask(__name__)
alarm_running = False

@app.route("/stop")
def stop_alarm():
    global alarm_running
    alarm_running = False
    return "Alarm Stopped"

def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    return ip

def start_alarm():
    global alarm_running
    alarm_running = True
    pygame.mixer.init()
    pygame.mixer.music.load("alarm.mp3")
    pygame.mixer.music.play(-1)  # loop

    while alarm_running:
        time.sleep(0.1)

    pygame.mixer.music.stop()

def generate_qr(ip):
    url = f"http://{ip}:5000/stop"
    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=5
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill='black', back_color='white')
    img.show()
    print("Scan this QR to stop alarm:", url)

if __name__ == "__main__":
    ip = get_ip()
    seconds_from_now = int(input("Enter the number of seconds from now to alarm: "))
    target_time = time.time() + seconds_from_now
    print(f"Alarm set to ring in {seconds_from_now} seconds...")

    while True:
        if time.time() >= target_time:
            print("Time reached! Alarm starting...")
            generate_qr(ip)
            threading.Thread(target=start_alarm).start()
            break
        time.sleep(0.5)  # check twice per second

    app.run(host="0.0.0.0", port=5000)
