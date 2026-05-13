"""Start the webhook listener for Teams notifications."""
import subprocess
import sys

def install_requirements():
    """Install required packages."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def start_listener():
    """Start the webhook listener."""
    print("🔧 Installing dependencies...")
    if not install_requirements():
        return
    
    print("🚀 Starting webhook listener...")
    print("📡 Listening for notifications on http://localhost:5000/webhook")
    print("🔍 Health check available at http://localhost:5000/health")
    print("⏹️  Press Ctrl+C to stop")
    
    try:
        from webhook_listener import app
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n👋 Webhook listener stopped")
    except Exception as e:
        print(f"❌ Error starting listener: {e}")

if __name__ == "__main__":
    start_listener()