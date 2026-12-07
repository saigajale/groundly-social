import sys
oil = sys.argv[1]; outdir = sys.argv[2]
code = compile(open('/home/claude/scripts/ftb_anim.py').read(), 'ftb_anim', 'exec')
FPS = 30; SLOW = 1.5; N = int(16.5 * FPS)
for i in range(N):
    exec(code, {'T': min(i / FPS / SLOW, 10.5), 'FRAME_SVG': f'{outdir}/f{i:04d}.svg', '__name__': 'x', 'OILKEY_IN': oil})
print(N)
