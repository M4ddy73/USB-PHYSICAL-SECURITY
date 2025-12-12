import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
import subprocess
import datetime
import cv2
import mysql.connector
import re
import os
import smtplib
import random
import string
from email.mime.text import MIMEText
import webbrowser

# Global variables for OTP
current_otp = None
used_otps = set()  # To track used OTPs

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="usb_physical_security"
    )

# Log events to a file
def log_event(event):
    with open("device_control.log", "a") as log_file:
        log_file.write(f"{datetime.datetime.now()}: {event}\n")

# Run a system command
def run_command(command):
    subprocess.run(command, shell=True)

# Enable/disable functionalities
def enable_usb_ports():
    command = r'reg add HKLM\SYSTEM\CurrentControlSet\Services\USBSTOR /v "Start" /t REG_DWORD /d 3 /f'
    run_command(command)
    log_event("USB ports enabled.")

def disable_usb_ports():
    command = r'reg add HKLM\SYSTEM\CurrentControlSet\Services\USBSTOR /v "Start" /t REG_DWORD /d 4 /f'
    run_command(command)
    log_event("USB ports disabled.")

def enable_wifi():
    command = r'netsh interface set interface "Wi-Fi" enabled'
    run_command(command)
    log_event("WiFi enabled.")

def disable_wifi():
    command = r'netsh interface set interface "Wi-Fi" disabled'
    run_command(command)
    log_event("WiFi disabled.")

def enable_ethernet():
    command = r'netsh interface set interface "Ethernet" enabled'
    run_command(command)
    log_event("Ethernet enabled.")

def disable_ethernet():
    command = r'netsh interface set interface "Ethernet" disabled'
    run_command(command)
    log_event("Ethernet disabled.")

def enable_webcam():
    command = r'reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam" /v Value /f'
    run_command(command)
    log_event("Webcam enabled.")

def disable_webcam():
    command = [
        r'reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam" /v Value /f',
        r'reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam" /v Value /t REG_DWORD /d 0 /f'
    ]
    for cmd in command:
        run_command(cmd)
    log_event("Webcam disabled.")

def capture_security_video():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        log_event("Failed to open webcam for security video.")
        return

    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    
    # Get current time and format it for the filename
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    filename = f'Security_Video_{timestamp}.avi'
    
    out = cv2.VideoWriter(filename, fourcc, 20.0, (640, 480))

    start_time = datetime.datetime.now()
    while (datetime.datetime.now() - start_time).seconds < 10:
        ret, frame = cap.read()
        if ret:
            out.write(frame)
        else:
            break

    cap.release()
    out.release()
    log_event(f"Security video captured: {filename}")

# Open the Project Info in the default web browser
def open_project_info():
    info_html_content = """
    <html>
    <head>
        <title>Project Information</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #f4f4f9;
                color: #333;
                margin: 0;
                padding: 20px;
            }
            .container {
                background-color: #fff;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
                border-radius: 8px;
                padding: 20px;
                max-width: 800px;
                margin: 0 auto;
            }
            h1 {
                color: #333;
                background-color: #0066cc;
                color: white;
                padding: 10px;
                border-radius: 5px;
                text-align: left;
                margin-top: 0;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }
            th {
                background-color: #f2f2f2;
                font-weight: bold;
            }
            .section-header {
                color: #333;
                font-weight: bold;
                font-size: 18px;
                margin-top: 30px;
                margin-bottom: 10px;
                border-bottom: 2px solid #ddd;
                padding-bottom: 5px;
                text-align: left;
            }
            p {
                line-height: 1.6;
                text-align: left;
            }
            .profile-pic {
                float: right;
                margin-left: 10px;
                border-radius: 50%;
                width: 60px;
                height: 60px;
            }
            .project-table th {
                background-color: #e6e6e6;
            }
            .project-table td {
                background-color: #f9f9f9;
            }
            .highlight {
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Project Information</h1>
            <img src="https://via.placeholder.com/60" alt="Profile Picture" class="profile-pic">
            <p>This project was developed by <span class="highlight">TEAM 23</span> as part of a <span class="highlight">Cyber Security Internship</span>. This project is designed to <span class="highlight">Secure the Organizations in Real World from Cyber Frauds performed by Hackers.</span></p>
            <table class="project-table">
                <tr>
                    <th>Project Details</th>
                    <th>Value</th>
                </tr>
                <tr>
                    <td>Project Name</td>
                    <td>USB Physical Security</td>
                </tr>
                <tr>
                    <td>Project Description</td>
                    <td>Implementing Physical Security Policy on USB Ports in Organization for Physical Security</td>
                </tr>
                <tr>
                    <td>Project Start Date</td>
                    <td>10-JUL-2024</td>
                </tr>
                <tr>
                    <td>Project End Date</td>
                    <td>10-AUG-2024</td>
                </tr>
                <tr>
                    <td>Project Status</td>
                    <td>Completed</td>
                </tr>
            </table>

            <div class="section-header">Developer Details</div>
            <table>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
		    <th>Employee ID</th>	
                </tr>
		<tr>
                    <td>Manikanta</td>
                    <td>mikeytoman073@gmail.com</td>
	            <td>ST#lS#6619</td>
                </tr>
                <tr>
                    <td>Ratna</td>
                    <td>Ratnahasika@gmail.com</td>
	            <td>ST#lS#6591</td>
                </tr>

		<tr>
                    <td>Gowtham</td>
                    <td>prabhagowtham333@gmail.com</td>
	            <td>ST#lS#6613</td>
                </tr>

                <tr>
                    <td>Navya</td>
                    <td>navyatanniru03@gmail.com</td>
	            <td>ST#lS#6599</td>
                </tr>
		<tr>
                    <td>Nandini</td>
                    <td>bhavyanandinijk123@gmail.com</td>
	            <td>ST#lS#6511</td>
                </tr>

            </table>

            <div class="section-header">Company Details</div>
            <table>
                <tr>
                    <th>Company</th>
                    <th>Contact Mail</th>
                </tr>
                <tr>
                    <td>Name</td>
                    <td>SUPRAJA TECHNOLOGIES</td>
                </tr>
                <tr>
                    <td>Email</td>
                    <td>suprajatechnologies@gmail.com</td>
                </tr>
            </table>
        </div>
    </body>
    </html>
    """
    path = os.path.abspath('project_info.html')
    with open(path, 'w') as file:
        file.write(info_html_content)
    webbrowser.open('file://' + path)


# Check if the email is a valid Gmail address
def is_valid_gmail(email):
    return re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', email) is not None

# Send OTP to the email
def send_otp(email, otp):
    smtp_server = 'smtp.gmail.com'
    smtp_port = 587
    sender_email = 'bob916052@gmail.com'  # Replace with your email
    sender_password = 'jgid wgvp amvs htxq'  # Replace with your email App Password

    msg = MIMEText(f"Your OTP is {otp}")
    msg['Subject'] = 'Your OTP Code'
    msg['From'] = sender_email
    msg['To'] = email

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, msg.as_string())
        print("OTP sent successfully.")
    except smtplib.SMTPException as e:
        print(f"Failed to send OTP: {e}")

# Generate OTP with alphanumeric and special characters
def generate_otp(length=8):
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.choices(characters, k=length))

# Registration logic with OTP
def register_user(email, password, otp_input):
    if not is_valid_gmail(email):
        log_event(f"Invalid email attempted for registration: {email}")
        return "Invalid Gmail address"

    if otp_input != current_otp:
        log_event(f"Invalid OTP entered for registration: {email}")
        return "Invalid OTP"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = %s", (email,))
    if cursor.fetchone():
        conn.close()
        log_event(f"Registration failed for existing user: {email}")
        return "User already exists"
    
    cursor.execute("INSERT INTO users (name, pass) VALUES (%s, %s)", (email, password))
    conn.commit()
    conn.close()
    log_event(f"New user registered: {email}")
    return "Registration successful"

# Handle registration
def handle_registration():
    email = email_entry.get()
    password = password_entry.get()
    otp_input = otp_entry.get()
    
    message = register_user(email, password, otp_input)
    register_status_label.config(text=message)

# Generate and send OTP
def generate_and_send_otp():
    global current_otp
    email = email_entry.get()
    password = password_entry.get()

    if not is_valid_gmail(email):
        error_label.config(text="Invalid Gmail address.")
        return

    if not password:
        error_label.config(text="Password cannot be empty.")
        return

    if not email or not password:
        error_label.config(text="Both email and password are required.")
        return

    current_otp = generate_otp()
    send_otp(email, current_otp)
    otp_prompt_label.config(text="OTP sent to your email. Please enter it below:")

#Registration window
def open_registration_window():
    global email_entry, password_entry, otp_entry, register_status_label, otp_prompt_label, error_label

    def register():
        handle_registration()

    registration_window = tk.Toplevel(root)
    registration_window.title("Register")
    registration_window.geometry("400x300")
    registration_window.configure(bg="#1e1e1e")  # Dark background

    style = ttk.Style()
    style.configure('TButton', background='#2e2e2e', foreground='#000000', font=('Arial', 12))
    style.map('TButton', background=[('active', '#333333')], foreground=[('active', '#000000')])

    # Create a grid for alignment
    ttk.Label(registration_window, text="Email:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=0, column=0, padx=10, pady=5, sticky="w")
    email_entry = ttk.Entry(registration_window, font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    email_entry.grid(row=0, column=1, padx=10, pady=5)

    ttk.Label(registration_window, text="Password:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=1, column=0, padx=10, pady=5, sticky="w")
    password_entry = ttk.Entry(registration_window, show="*", font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    password_entry.grid(row=1, column=1, padx=10, pady=5)

    send_otp_button = ttk.Button(registration_window, text="Send OTP", command=generate_and_send_otp, style='TButton')
    send_otp_button.grid(row=2, column=0, columnspan=2, pady=10, sticky="n")  # Centered

    otp_prompt_label = ttk.Label(registration_window, text="", font=("Arial", 12), foreground="#00bfff", background="#1e1e1e")
    otp_prompt_label.grid(row=3, column=0, columnspan=2, pady=5, sticky="n")  # Centered

    ttk.Label(registration_window, text="Enter OTP:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=4, column=0, padx=10, pady=5, sticky="w")
    otp_entry = ttk.Entry(registration_window, font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    otp_entry.grid(row=4, column=1, padx=10, pady=5)

    ttk.Button(registration_window, text="Register", command=register, style='TButton').grid(row=5, column=0, columnspan=2, pady=10, sticky="n")  # Centered

    register_status_label = ttk.Label(registration_window, text="", font=("Arial", 12), background="#1e1e1e", foreground="#00ff00")
    register_status_label.grid(row=6, column=0, columnspan=2, pady=5, sticky="n")  # Centered

    error_label = ttk.Label(registration_window, text="", font=("Arial", 12), foreground="#ff4500", background="#1e1e1e")
    error_label.grid(row=7, column=0, columnspan=2, pady=5, sticky="n")  # Centered

# Verify user credentials
def verify_user(email, password):
    if not is_valid_gmail(email):
        log_event(f"Invalid email attempted for login: {email}")
        return False

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = %s AND pass = %s", (email, password))
    user_exists = cursor.fetchone() is not None
    conn.close()
    if user_exists:
        log_event(f"Login successful for user: {email}")
    else:
        log_event(f"Login failed for user: {email}")
    return user_exists

# Generate and send OTP for login
def generate_and_send_otp_login():
    global current_otp
    email = email_entry_login.get()
    password = password_entry_login.get()

    if not is_valid_gmail(email):
        error_label_login.config(text="Invalid Gmail address.")
        return

    if not password:
        error_label_login.config(text="Password cannot be empty.")
        return

    if not email or not password:
        error_label_login.config(text="Both email and password are required.")
        return

    if not verify_user(email, password):
        error_label_login.config(text="Invalid credentials.")
        capture_security_video()
        return

    current_otp = generate_otp()
    send_otp(email, current_otp)
    otp_prompt_label_login.config(text="OTP sent to your email. Please enter it below:")

#Login_window
def open_login_window():
    global email_entry_login, password_entry_login, otp_entry_login, otp_prompt_label_login, error_label_login

    def login():
        email = email_entry_login.get()
        password = password_entry_login.get()
        otp_input = otp_entry_login.get()

        if otp_input != current_otp:
            error_label_login.config(text="Invalid OTP.")
            capture_security_video()
            return

        if verify_user(email, password):
            login_window.destroy()
            open_device_control_window()
        else:
            error_label_login.config(text="Invalid credentials or OTP.")

    def generate_otp():
        generate_and_send_otp_login()

    login_window = tk.Toplevel(root)
    login_window.title("Login")
    login_window.geometry("400x300")
    login_window.configure(bg="#1e1e1e")  # Dark background

    style = ttk.Style()
    style.configure('TButton', background='#2e2e2e', foreground='#000000', font=('Arial', 12))
    style.map('TButton', background=[('active', '#333333')], foreground=[('active', '#000000')])

    # Create a grid for alignment
    ttk.Label(login_window, text="Email:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=0, column=0, padx=10, pady=5, sticky="w")
    email_entry_login = ttk.Entry(login_window, font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    email_entry_login.grid(row=0, column=1, padx=10, pady=5)

    ttk.Label(login_window, text="Password:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=1, column=0, padx=10, pady=5, sticky="w")
    password_entry_login = ttk.Entry(login_window, show="*", font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    password_entry_login.grid(row=1, column=1, padx=10, pady=5)

    send_otp_button_login = ttk.Button(login_window, text="Send OTP", command=generate_otp, style='TButton')
    send_otp_button_login.grid(row=2, column=0, columnspan=2, pady=10, sticky="n")  # Centered

    otp_prompt_label_login = ttk.Label(login_window, text="", font=("Arial", 12), foreground="#00bfff", background="#1e1e1e")
    otp_prompt_label_login.grid(row=3, column=0, columnspan=2, pady=5, sticky="n")  # Centered

    ttk.Label(login_window, text="Enter OTP:", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff").grid(row=4, column=0, padx=10, pady=5, sticky="w")
    otp_entry_login = ttk.Entry(login_window, font=("Arial", 12), width=25, background="#2e2e2e", foreground="#000000")  # Smaller width
    otp_entry_login.grid(row=4, column=1, padx=10, pady=5)

    ttk.Button(login_window, text="Login", command=login, style='TButton').grid(row=5, column=0, columnspan=2, pady=10, sticky="n")  # Centered

    error_label_login = ttk.Label(login_window, text="", font=("Arial", 12), foreground="#ff4500", background="#1e1e1e")
    error_label_login.grid(row=6, column=0, columnspan=2, pady=5, sticky="n")  # Centered

#Device Control Window
def open_device_control_window():
    def check_logs():
        with open("device_control.log", "r") as log_file:
            logs = log_file.read()
            log_window = tk.Toplevel(device_control_window)
            log_window.title("Logs")
            log_window.geometry("600x400")
            log_text = scrolledtext.ScrolledText(log_window, wrap=tk.WORD, font=("Arial", 12), bg="#2e2e2e", fg="#ffffff")
            log_text.pack(expand=True, fill='both')
            log_text.insert(tk.END, logs)

    def apply_action(action, device_type):
        if device_type == "USB":
            if action == "Enable":
                enable_usb_ports()
                status_label.config(text="USB ports enabled.")
            elif action == "Disable":
                disable_usb_ports()
                status_label.config(text="USB ports disabled.")
        elif device_type == "WiFi":
            if action == "Enable":
                enable_wifi()
                status_label.config(text="WiFi enabled.")
            elif action == "Disable":
                disable_wifi()
                status_label.config(text="WiFi disabled.")
        elif device_type == "Ethernet":
            if action == "Enable":
                enable_ethernet()
                status_label.config(text="Ethernet enabled.")
            elif action == "Disable":
                disable_ethernet()
                status_label.config(text="Ethernet disabled.")
        elif device_type == "Webcam":
            if action == "Enable":
                enable_webcam()
                status_label.config(text="Webcam enabled.")
            elif action == "Disable":
                disable_webcam()
                status_label.config(text="Webcam disabled.")
        log_event(f"{device_type} {action.lower()}d.")

    def on_apply_button_click():
        device_type = device_type_combobox.get()
        action = action_combobox.get()
        if device_type and action:
            apply_action(action, device_type)
        else:
            status_label.config(text="Please select both device type and action.")

    device_control_window = tk.Toplevel(root)
    device_control_window.title("Device Control")
    device_control_window.geometry("600x400")
    device_control_window.configure(bg="#1e1e1e")

    ttk.Label(device_control_window, text="Device Control", font=("Arial", 16), background="#1e1e1e", foreground="#ffffff").pack(pady=10)

    device_type_combobox = ttk.Combobox(device_control_window, values=["USB", "WiFi", "Ethernet", "Webcam"], font=("Arial", 12))
    device_type_combobox.set("Select Device Type")
    device_type_combobox.pack(pady=5)
    
    action_combobox = ttk.Combobox(device_control_window, values=["Enable", "Disable"], font=("Arial", 12))
    action_combobox.set("Select Action")
    action_combobox.pack(pady=5)

    apply_button = ttk.Button(device_control_window, text="Apply", command=on_apply_button_click)
    apply_button.pack(pady=10)

    ttk.Button(device_control_window, text="Check Logs", command=check_logs).pack(pady=10)

    status_label = ttk.Label(device_control_window, text="", font=("Arial", 12), background="#1e1e1e", foreground="#ffffff")
    status_label.pack(pady=10)
# Main window
root = tk.Tk()
root.title("Main Window")
root.geometry("400x300")
root.configure(bg="#2e2e2e")

# Configure the style for dark theme
style = ttk.Style()
style.configure('TLabel', background='#2e2e2e', foreground='#ffffff', font=("Arial", 16))
style.configure('TButton', background='#4e4e4e', foreground='#000000', font=("Arial", 12))
style.map('TButton',
          background=[('active', '#5e5e5e')],
          foreground=[('pressed', '#000000'), ('active', '#000000')])

# Create widgets
ttk.Label(root, text="Device Control Application", font=("Arial", 16)).pack(pady=20)

ttk.Button(root, text="Register", command=open_registration_window).pack(pady=10)
ttk.Button(root, text="Login", command=open_login_window).pack(pady=10)
ttk.Button(root, text="Project Info", command=open_project_info).pack(pady=10)

root.mainloop()