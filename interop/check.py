"""Drive the compiled client through a loopback-only broker."""
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time


def replay(replies):
    data = subprocess.run([sys.argv[1]], input=replies, stdout=subprocess.PIPE,
                          check=True, timeout=5).stdout
    return data.decode().splitlines()


def receive(stream):
    # All packets in this exchange have one-byte remaining lengths.
    header = stream.read(2)
    assert len(header) == 2 and header[1] < 128, header
    data = stream.read(header[1])
    assert len(data) == header[1]
    return header + data


def exercise(sock, port):
    sock.settimeout(4)
    with sock.makefile('rb') as stream:
        sock.sendall(bytes.fromhex(replay(b'')[0]))
        ack = receive(stream)
        assert ack == b'\x20\x02\x00\x00', ack
        outgoing = replay(ack)
        sock.sendall(bytes.fromhex(outgoing[1]))
        suback = receive(stream)
        assert suback == b'\x90\x03' + bytes.fromhex(outgoing[1])[2:4] + b'\x01', suback
        topic = 'weather/garden/temperature'
        subprocess.run(['mosquitto_pub', '-h', '127.0.0.1', '-p', str(port),
                        '-t', topic, '-m', '21'], check=True, timeout=5)
        packet = receive(stream)
        assert replay(ack + suback + packet) == outgoing + [topic + ' 3231']
        assert replay(ack + suback + packet[:-1]) == outgoing


with tempfile.TemporaryDirectory() as work:
    with socket.socket() as reserve:
        reserve.bind(('127.0.0.1', 0))
        port = reserve.getsockname()[1]
    config = Path(work) / 'mosquitto.conf'
    config.write_text(f'listener {port} 127.0.0.1\nallow_anonymous true\npersistence false\n')
    broker = subprocess.Popen(['mosquitto', '-c', str(config)])
    try:
        until = time.monotonic() + 5
        while broker.poll() is None and time.monotonic() < until:
            try:
                connection = socket.create_connection(('127.0.0.1', port), timeout=1)
            except ConnectionRefusedError:
                time.sleep(0.05)
                continue
            with connection:
                exercise(connection, port)
            break
        else:
            raise RuntimeError('Mosquitto did not start')
    finally:
        broker.terminate()
        try:
            broker.wait(timeout=5)
        except subprocess.TimeoutExpired:
            broker.kill()
            broker.wait()
print('Mosquitto delivered the subscribed topic and payload')
