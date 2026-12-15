"""LAN relay. The host owns the world simulation, clients own movement."""
import math
import random
import socket
import threading
import time
import uuid
from protocol import pack, unpack, MAX_MESSAGE

TICK_RATE = 20


class GameServer:
    def __init__(self, port=7777, world_seed=None):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("0.0.0.0", port))
        self.sock.listen(8)
        self.sock.settimeout(0.5)
        self.port = self.sock.getsockname()[1]
        self.clients, self.players, self.world_state = {}, {}, {}
        self.chat_log = []
        self.lock = threading.RLock()
        self.running = True
        self.world_seed = world_seed if world_seed is not None else random.randrange(1000000)

    def start(self):
        threading.Thread(target=self.accept_loop, daemon=True).start()
        while self.running:
            self.broadcast_state()
            time.sleep(1 / TICK_RATE)

    def accept_loop(self):
        while self.running:
            try:
                conn, _ = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            conn.settimeout(5)
            with self.lock:
                full = len(self.clients) >= 8
            if full:
                conn.close()
                continue
            pid = uuid.uuid4().hex
            try:
                conn.sendall(pack({"type": "welcome", "id": pid, "world_seed": self.world_seed}))
            except OSError:
                conn.close()
                continue
            with self.lock:
                self.clients[pid] = conn
            threading.Thread(target=self.client_loop, args=(pid, conn), daemon=True).start()

    def client_loop(self, pid, conn):
        buffer = b""
        try:
            while self.running:
                try:
                    chunk = conn.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    break
                buffer += chunk
                if len(buffer) > MAX_MESSAGE:
                    break
                while b"\n" in buffer:
                    raw, buffer = buffer.split(b"\n", 1)
                    self.handle_message(pid, unpack(raw))
        except (OSError, ValueError, KeyError, TypeError):
            pass
        finally:
            self.disconnect(pid)

    def disconnect(self, pid):
        with self.lock:
            conn = self.clients.pop(pid, None)
            self.players.pop(pid, None)
        if conn:
            conn.close()

    def handle_message(self, pid, msg):
        with self.lock:
            kind = msg.get("type")
            if kind == "join":
                self.players[pid] = {"name": str(msg.get("name", "Герой"))[:32],
                                     "class": msg.get("class", "Mickeye"),
                                     "x": 0, "y": 0, "hp": 100, "dir": 1,
                                     "state": "idle", "scene": "playing", "attack": False}
            elif kind == "input" and pid in self.players:
                data, p = msg.get("data", {}), self.players[pid]
                if not isinstance(data, dict):
                    return
                for key in ("x", "y", "hp"):
                    value = float(data.get(key, p[key]))
                    if math.isfinite(value):
                        p[key] = max(-1000, min(1000000, value))
                p["dir"] = 1 if data.get("dir", 1) > 0 else -1
                p["state"] = str(data.get("state", "idle"))[:20]
                p["scene"] = str(data.get("scene", "playing"))[:24]
                p["attack"] = bool(data.get("attack", False))
                p["on_ground"] = bool(data.get("on_ground", True))
            elif kind == "chat" and pid in self.players:
                self.chat_log.append(f'{self.players[pid]["name"]}: {str(msg.get("text", ""))[:240]}')
                self.chat_log = self.chat_log[-10:]

    def publish(self, state):
        with self.lock:
            self.world_state = state

    def broadcast_state(self):
        with self.lock:
            payload = pack({"type": "state", "world_seed": self.world_seed,
                            "players": self.players, "chat": self.chat_log,
                            "world": self.world_state})
            clients = list(self.clients.items())
        for pid, conn in clients:
            try:
                conn.sendall(payload)
            except OSError:
                self.disconnect(pid)

    def close(self):
        self.running = False
        self.sock.close()
        with self.lock:
            ids = list(self.clients)
        for pid in ids:
            self.disconnect(pid)
