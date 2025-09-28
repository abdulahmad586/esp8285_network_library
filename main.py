from socket_client import SocketClient
import time


def main():
    ssid = "myWifiSSID"
    password = "myWifiPassKey"

    def on_data(data):
        print(f"Message from server: {data}")

    client = SocketClient(ssid, password, "xxx.xxx.xxx.xxx", "3000", conn_id=0, on_receive_data=on_data)

    # Connect to Wi-Fi
    if not client.connect():
        print("❌ Client connection failed")
        return

    print("✅ Client connected")
    time.sleep(1)
    client.send("Hello buddy, what's up?")
    time.sleep(5)
    client.loop()
    time.sleep(10)

if __name__ == "__main__":
    main()
