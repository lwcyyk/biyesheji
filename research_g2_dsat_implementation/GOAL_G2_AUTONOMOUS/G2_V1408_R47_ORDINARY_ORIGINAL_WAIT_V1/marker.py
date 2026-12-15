import sys
assert sys.argv[1:]==['--blocked-marker-only']
assert sys.stdin.buffer.read(1)==b'G'
sys.stdout.buffer.write(b'R1407-original-out\n')
sys.stderr.buffer.write(b'R1407-original-err\n')
