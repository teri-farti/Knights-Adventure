"""Bounded JSON transport. Only the main thread touches Pygame."""
import socket
import threading
from protocol import pack, unpack, MAX_MESSAGE


class GameClient:
    def __init__(self, ip, port=7777):
        self.sock = socket.create_connection((ip, port), timeout=5)
        self.lock = threading.Lock()
        self.latest = None
        self.connected = True
        self.ready = threading.Event()
        self.id = None
        self.world_seed = None
        self.error = ""
        threading.Thread(target=self.listen, daemon=True).start()
        if not self.ready.wait(5):
            self.close()
            raise ConnectionError("Сервер не ответил")

    def listen(self):
        buffer = b""
        try:
            while self.connected:
                chunk = self.sock.recv(65536)
                if not chunk:
                    break
                buffer += chunk
                if len(buffer) > MAX_MESSAGE:
                    raise ValueError("Message too large")
                while b"\n" in buffer:
                    raw, buffer = buffer.split(b"\n", 1)
                    msg = unpack(raw)
                    if msg["type"] == "welcome":
                        self.id = msg["id"]
                        self.world_seed = msg["world_seed"]
                        self.ready.set()
                    elif msg["type"] == "state":
                        with self.lock:
                            self.latest = msg
        except (OSError, ValueError, KeyError) as exc:
            self.error = str(exc)
        finally:
            self.connected = False
            self.sock.close()

    def poll(self):
        with self.lock:
            data, self.latest = self.latest, None
            return data

    def send(self, data):
        if self.connected:
            try:
                self.sock.sendall(pack(data))
            except OSError as exc:
                self.error = str(exc)
                self.close()

    def send_join(self, player_name, player_class):
        self.send({"type": "join", "name": player_name, "class": player_class})

    def send_input(self, data):
        self.send({"type": "input", "data": data})

    def send_chat(self, text):
        self.send({"type": "chat", "text": text[:240]})

    def close(self):
        self.connected = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.sock.close()
