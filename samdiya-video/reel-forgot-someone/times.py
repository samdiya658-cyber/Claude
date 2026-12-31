"""Which raw frame each reel frame shows. python3 times.py A_SDR B_SDR MODEL OUT WORKER WORKERS   (B = forgets and leaves, A = comes back with the partner)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reel-walk-turn")); import slowmo
N, CUT = 482, 183  # frames at 30 a second; frame 183 is the black one
B = [(50 + i if i < 156 else min(225, round(50 + 156 + (i - 156) * .72))) if i < CUT else None for i in range(N)]  # normal speed; empty garden stretched a little
A = [None if i < CUT else 48 + (i - CUT) * .5 for i in range(N)]  # half speed: the partner's turn (raw frame 130) lands on the beat at 11.6 s
if __name__ == "__main__":
    a, b, m, o, me, n = sys.argv[1:]; slowmo.run(b, m, o, int(me), int(n), B); slowmo.run(a, m, o, int(me), int(n), A)
