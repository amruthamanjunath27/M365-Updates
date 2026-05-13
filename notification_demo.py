import platform
import subprocess
import smtplib
from email.mime.text import MIMEText

def send_notification(type, title, message, **kwargs):
    if type == "desktop":
        if platform.system() == "Windows":
            subprocess.run(['powershell', '-Command', f'[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null; $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02); $template.SelectSingleNode("//text[@id=1]").InnerText = "{title}"; $template.SelectSingleNode("//text[@id=2]").InnerText = "{message}"; $toast = [Windows.UI.Notifications.ToastNotification]::new($template); [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Demo App").Show($toast)'])
    
    elif type == "email":
        smtp_server = kwargs.get('smtp_server', 'smtp.gmail.com')
        smtp_port = kwargs.get('smtp_port', 587)
        sender = kwargs.get('sender')
        password = kwargs.get('password')
        recipient = kwargs.get('recipient')
        
        msg = MIMEText(message)
        msg['Subject'] = title
        msg['From'] = sender
        msg['To'] = recipient
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender, password)
            server.send_message(msg)
    
    elif type == "console":
        print(f"🔔 {title}: {message}")

# Demo usage
if __name__ == "__main__":
    # Desktop notification
    send_notification("desktop", "Demo Alert", "Your demo is ready!")
    
    # Console notification
    send_notification("console", "Demo Status", "Demo completed successfully")
    
    # Email notification (uncomment and add credentials)
    # send_notification("email", "Demo Complete", "Your demo has finished running", 
    #                  sender="your@email.com", password="your_password", recipient="recipient@email.com")