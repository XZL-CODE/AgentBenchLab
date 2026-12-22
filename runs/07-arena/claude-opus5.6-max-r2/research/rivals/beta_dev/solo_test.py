import sys, time
from duel import load, engine
m = load(sys.argv[1]); a = b = 0; tr = 0
for seed in range(1, 21):
    w = engine.make_map(seed)
    bot = m.Bot({"type":"init","you":0,"turns":100,"cap":40,"nodes":w["nodes"],"edges":w["edges"],"bases":w["bases"]})
    bot.open_book(w["owner"], w["troops"], float(sys.argv[2])); a += bot.z0; b += bot.z1; tr += bot.tries
print("solo base", a/20, "searched", b/20, "tries", tr/20)
