import sys
assert sys.argv[1:]==['--ordinary-stream-markers']
assert sys.stdin.buffer.read(1)==b'G'
assert sys.stdout.buffer.write(bytes(range(256))*128)==32768
sys.stdout.buffer.flush()
assert sys.stderr.buffer.write(bytes(reversed(range(256)))*32)==8192
sys.stderr.buffer.flush()
