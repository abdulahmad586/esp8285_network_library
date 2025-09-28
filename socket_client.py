from wifi_manager import WifiManager
import time 

class SocketClient:
    
    def __init__(self, wifiSSID, wifiPasskey, remote_ip, remote_port, conn_id=0, on_receive_data=None):
        self.wifi = WifiManager(wifiSSID, wifiPasskey, data_handler=self._on_esp_data_received)
        self.remote_ip = remote_ip
        self.remote_port = remote_port
        self.conn_id = conn_id
        self.on_receive_data = on_receive_data

    def _on_esp_data_received(self, data):
        # ESP delivers TCP data like: +IPD,<len>:<payload>
        if isinstance(data, bytes):
            data = data.decode()
        if data.strip().startswith("+IPD"):
            try:
                header, payload = data.split(":", 1)
                if self.on_receive_data:
                    self.on_receive_data(payload.strip())
            except ValueError:
                print("[TCP RAW]", data)
        else:
            print("[ESP RAW]", data.strip())

    def _connect_to_socket(self):
        if not self.wifi.connected:
            print("Wifi is not connected")
            return False

        # Build AT command properly
        cmd = f'AT+CIPSTART={self.conn_id},"TCP","{self.remote_ip}",{self.remote_port}'
        
        # Attempt connection with expected responses
        success = self.wifi.esp_send_command(cmd, ["OK", "ALREADY CONNECTED", "CONNECT"], 10000)
        
        if success:
            print(f"TCP connection to {self.remote_ip}:{self.remote_port} established")
            return True
        else:
            print("Failed to establish TCP connection")
            return False

    def send(self, message: str):
        # Send message to the TCP server
        length = len(message)
        cmd = f"AT+CIPSEND={self.conn_id},{length}"
        success = self.wifi.esp_send_command(cmd, [">"])
        if not success:
            print("Failed to send data")
            return False
        # Now send actual data
        success = self.wifi.esp_send_command(message, ["SEND OK"])
        if success:
            print(f"[SENT] {message}")
        else:
            print("Failed to send message")
        return success

    def loop(self):
        self.wifi.loop()
    def connect(self):
        if self.wifi.connect():
            print("Connected to wifi, attempting socket connection")
            return self._connect_to_socket()

    def disconnect(self):
        self.wifi.disconnect()