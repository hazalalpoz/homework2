import socket
from threading import Thread

class Connection:
    def __init__(self, address, port):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.connected = True
        print('connecting to server')
        self.sock.connect((address, port))
        print('connected')
        self.setup_username()

    def setup_username(self):
        while True:
            server_msg = self.recv()
            print(server_msg)
            
            if "write your name" in server_msg:
                username = input()
                self.send(username)
            elif "Username already taken" in server_msg:
                print("Username taken, try again...")
                username = input()
                self.send(username)
            elif "Welcome" in server_msg:
                break
            else:
                break

    def send(self, text):
        try:
            for i in range(0, len(text), 1024):
                chunk = text[i:i + 1024]
                self.sock.send(chunk.encode('utf-8'))
        except:
            self.connected = False
            print("Connection lost while sending")

    def recv(self):
        try:
            full_message = ""
            while True:
                chunk = self.sock.recv(1024).decode('utf-8')
                if not chunk:
                    self.connected = False
                    break
                full_message += chunk
                if len(chunk) < 1024:
                    break
            return full_message
        except:
            self.connected = False
            return "Connection lost"

    def close(self):
        self.connected = False
        try:
            self.sock.close()
        except:
            pass

class Display(Thread):
    def __init__(self, conn):
        super().__init__()
        self.conn = conn
        self.daemon = True
        self.start()

    def run(self):
        while self.conn.connected:
            text = self.conn.recv()
            if not self.conn.connected:
                break
            print(text)

class Input(Thread):
    def __init__(self, conn):
        super().__init__()
        self.conn = conn
        self.daemon = True
        self.start()

    def run(self):
        while self.conn.connected:
            try:
                text = input()
                if not self.conn.connected:
                    break
                self.conn.send(text)
                    
                if text.lower() == "test big":
                    big_message = "A" * 5000
                    self.conn.send(big_message)
                    
            except EOFError:
                break
            except Exception as e:
                break

if __name__ == '__main__':
    try:
        conn = Connection('127.0.0.1', 9000)
        display = Display(conn)
        keyboard = Input(conn)

        display.join()
        keyboard.join()

    except KeyboardInterrupt:
        print("\nClient shutting down...")
    except Exception as e:
        print(f"Client error: {e}")
    finally:
        conn.close()