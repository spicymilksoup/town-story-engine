"""Staging for "Don't Be Last": writes bounce/clips/dont_be_last/plan.json."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bounce", "clips", os.environ.get("CLIP", "dont_be_last"))
def d(who, do, at=0, **k): return dict(who=who, do=do, at=at, **k)
def s(on, at=0, size="medium", az=0, height="chest", **k): return dict(on=on, at=at, size=size, az=az, height=height, **k)
UP = {"rarm.swing": 165, "larm.swing": 165}
SAD = {"head.nod": 14, "torso.pitch": 6}
B = []
def beat(text, place, do, shots, life=(0, 2), set="playground", **k):
    b = dict(text=text, set=set, place=place, do=do, shots=shots, life=list(life), **k)
    if set == "playground": b["look"] = "day"
    B.append(b)
beat("In this town, whoever gets picked last sinks into the ground. Forever.",
     {"remy": [0, 1, 0], "jax": [-5.5, -1, -25], "mia": [5.5, -1, 25]},
     [d("remy", "face", face="scream"), d("remy", "sink", 0, to=3.0, dur=0.6, slam=True), d("remy", "pose", 0.1, pose=UP, keep=True),
      d("jax", "shock", "w3"), d("mia", "shock", "w4"), d("remy", "sink", "w7", to=4.2, dur=0.5), d("remy", "sink", "w10", to=8.5, dur=0.8, slam=True),
      d("jax", "look", "w11", nod=20), d("mia", "look", "w11", nod=20)],
     [s("remy", 0, "medium", 15, punch=0.1), s("remy", "w4", "close", -20), s(["jax", "remy", "mia"], "w7", "medium", 0, "high"), s("mia", "w11", "medium", -10)])
beat("Monday, soccer. Goodbye, Ben.", {"ben": [0, 0.5, 0], "kai": [-6, -1, -40]},
     [d("ben", "face", face="worried"), d("ben", "sink", "w2", to=3.2, dur=0.4, slam=True), d("ben", "wave", "w2+0.3", face="worried"), d("ben", "sink", "w3+0.2", to=8.5, dur=0.5)],
     [s(["ben", "prop:soccer"], 0, "medium", 0, world_az=True), s("ben", "w2", "medium", -20, "high", pose_at="w2+0.3")],
     props=[dict(prop="soccer_ball", name="soccer", pos=[2.4, 1.6, 0])])
beat("Tuesday, tag. Goodbye, Zoe.", {"zoe": [-9, 0.5, -90], "nora": [6, -1, 40]},
     [d("zoe", "run", 0, to=[0, 0.5], stop=True), d("nora", "face", face="joy"), d("zoe", "turn", "w1+0.4", yaw=0), d("zoe", "face", "w2", face="shock"),
      d("zoe", "sink", "w2", to=3.2, dur=0.4, slam=True), d("zoe", "wave", "w2+0.3", face="worried"), d("zoe", "sink", "w3+0.4", to=8.5, dur=0.5)],
     [s("zoe", 0, "medium", 40, follow=True), s("zoe", "w2", "medium", 20, "high", pose_at="w2+0.2")])
beat("I'm Theo. The slowest kid in school.", {"theo": [0, 0.5, 0], "jax": [-11, -2.6, -90], "mia": [-16, -4.6, -90]},
     [d("theo", "wave", "w0", face="happy"), d("jax", "run", "w2", to=[24, -2.6]), d("mia", "run", "w2+0.1", to=[20, -6.5]),
      d("theo", "look", "w4", turn=-35), d("theo", "face", "w4", face="worried")],
     [s("theo", 0, "medium", 10), s("theo", "w2", "wide", -15)], set="school_front", life=(0, 1))
beat("I've never been picked first for anything. Not even by my mom. And I'm her only kid.",
     {"theo": [-2.4, 1, -15], "mom": [2.6, 0, 20]},
     [d("theo", "face", face="sad"), d("theo", "pose", "w1", pose=SAD), d("mom", "hold", 0, item="phone"), d("mom", "look", "w10", turn=25), d("mom", "face", "w11", face="sus"),
      d("theo", "shock", "w12"), d("theo", "face", "w15", face="teary")],
     [s("theo", 0, "medium", 10), s(["theo", "mom"], "w7", "wide", 0), s("mom", "w10", "medium", -10), s("theo", "w12", "close", 5)], set="driveway")
beat("The only reason I'm still here is Lily. My best friend picks me every single time.",
     {"theo": [-2.4, 0.5, -10], "lily": [2.4, 0.5, 10]},
     [d("theo", "face", face="happy"), d("lily", "wave", "w6", face="happy"), d("lily", "point", "w10", xy=[-1.5, 7], face="joy"),
      d("lily", "hop", "w14"), d("theo", "hop", "w15"), d("theo", "face", "w14", face="joy")],
     [s("theo", 0, "medium", 10), s("lily", "w5", "medium", -10), s("lily", "w9", "medium", -15), s(["theo", "lily"], "w12", "medium", 0, world_az=True)])
beat("But the rule has one tiny hole. It never says who's allowed to start a team.",
     {"theo": [-2.8, 0, -15], "remy": [2.6, 1.5, 0, 3.4]},
     [d("theo", "face", face="sus"), d("theo", "look", "w4", turn=-30, nod=15), d("remy", "wave", "w5", face="worried"),
      d("theo", "pose", "w8", pose={"rarm.swing": 120, "rarm.raise": -20}), d("theo", "face", "w12", face="smug"), d("theo", "nod", "w14")],
     [s("theo", 0, "medium", 10), s("remy", "w4", "medium", -10), s("theo", "w7", "medium", -15), s("theo", "w12", "close", 10)], signs=[dict(text="THE RULE", over="theo", show="w1", hide="w4")])
beat("On Friday, the principal chose the captains. He did not choose Lily.",
     {"principal": [0, 0, 0], "jax": [-5, 2, -30], "mia": [5, 2, 30], "lily": [9.5, 0, 20]},
     [d("principal", "face", face="smug"), d("principal", "point", "w4", xy=[-5, 4]), d("jax", "hop", "w5"), d("jax", "face", "w5", face="joy"), d("mia", "hop", "w6"),
      d("principal", "look", "w7", turn=-30), d("lily", "face", "w8", face="sad"), d("lily", "pose", "w9", pose=SAD)],
     [s("principal", 0, "medium", 10, "ground"), s(["jax", "principal"], "w4", "wide", 0), s("principal", "w7", "close", -10), s("lily", "w10", "medium", 5)])
front = {"kai": [-7.2, 1.5, -10], "theo": [-2, 1.5, -5], "lily": [2, 1.5, 5], "milo": [7.2, 1.5, 10], "nora": [11, 1.5, 10]}
back = {"ivy": [-9.5, -2.2, 0], "rosa": [-4.8, -2.2, 0], "dex": [0, -2.2, 0], "tess": [4.8, -2.2, 0], "skye": [9.5, -2.2, 0]}
beat("The line got shorter. Ten kids. Five kids. Two. Just me and Lily.", {**front, **back},
     [d("ivy", "run", "w5", to=[-40, -2.2]), d("rosa", "run", "w5+0.2", to=[-40, -6.5]), d("dex", "run", "w5+0.7", to=[-24, -14]), d("tess", "run", "w5+0.2", to=[40, -6.5]), d("skye", "run", "w5", to=[40, -2.2]),
      d("kai", "run", "w7", to=[-34, 1.5]), d("milo", "run", "w7+0.6", to=[34, 0.5]), d("nora", "run", "w7-0.1", to=[34, 5]),
      d("theo", "look", "w5", turn=25), d("lily", "look", "w7", turn=-25), d("theo", "face", "w8", face="worried"), d("lily", "face", "w8", face="worried"),
      d("theo", "look", "w10", turn=-35), d("lily", "look", "w10", turn=35)],
     [s(["kai", "theo", "lily", "milo"], 0, "wide", 0, "high"), s(["theo", "lily"], "w5", "wide", 15), s(["theo", "lily"], "w8", "medium", 0)],
     life=(0, 0), signs=[dict(text="10", pos=[0, -2, 8.6], show="w4", hide="w6"), dict(text="5", pos=[0, -2, 8], show="w6", hide="w8"), dict(text="2", pos=[0, 0, 7.4], show="w8")])
beat("The captain pointed at me. Me! And the ground opened under Lily. She waved goodbye.",
     {"jax": [-8, 1, -60], "theo": [-2, 0.5, 10], "lily": [4, 0.5, 5]},
     [d("jax", "point", "w2", xy=[-3, 3], face="smug"), d("theo", "shock", "w5"), d("theo", "face", "w5+0.5", face="joy"),
      d("lily", "face", "w6", face="shock"), d("lily", "sink", "w9", to=2.4, dur=0.5, slam=True), d("theo", "look", "w10", turn=-50), d("theo", "face", "w10", face="shock"),
      d("lily", "wave", "w12", face="teary"), d("lily", "sink", "w14", to=3.6, dur=0.6)],
     [s("jax", 0, "medium", 20), s("theo", "w5", "close", 5), s("lily", "w6", "medium", -15), s("lily", "w12", "close", 10)])
beat("So I ran back and yelled, \"New team! And I pick Lily!\"",
     {"theo": [-13, 1, -90], "lily": [4, 0.5, 5, 3.6]},
     [d("theo", "run", 0, to=[-2.4, 1], stop=True), d("lily", "face", face="teary"), d("theo", "turn", "w6-0.1", yaw=-25), d("theo", "pose", "w6", pose=UP, face="scream"),
      d("theo", "point", "w8", xy=[3, 4], face="joy"), d("lily", "face", "w9", face="shock"), d("lily", "sink", "w10", to=4.0, dur=0.3)],
     [s("theo", 0, "medium", 40, follow=True), s("theo", "w6", "medium", 10, punch="w6"), s("lily", "w10", "close", -5)])
beat("The ground stopped. Lily popped right back out.", {"theo": [-3.4, 1, -25], "lily": [3.4, 0.5, 10, 4.0]},
     [d("lily", "look", "w1", nod=15), d("lily", "face", "w2", face="sus"), d("lily", "pop", "w4"), d("lily", "face", "w4", face="joy"), d("theo", "pose", "w5", pose=UP, face="joy")],
     [s("lily", 0, "medium", -10), s("lily", "w4-0.1", "wide", 10), s(["theo", "lily"], "w6", "wide", 0)])
beat("So I picked Ben. And Zoe. And every kid who ever got picked last. They popped up everywhere!",
     {"theo": [0, -2, 0], "ben": [-4.2, 1.5, -10, 7.5], "zoe": [4.2, 1.5, 10, 7.5], "remy": [-8, -2.4, -10, 7.5], "kai": [8, -2.4, 10, 7.5], "rosa": [-4.6, -4, 0, 7.5], "milo": [4.6, -4, 0, 7.5]},
     [d("theo", "point", "w2", xy=[-3, 5], face="joy"), d("ben", "pop", "w3"), d("ben", "face", "w3", face="joy"), d("theo", "point", "w4", xy=[3, 5]), d("zoe", "pop", "w5"), d("zoe", "face", "w5", face="joy"),
      d("theo", "pose", "w7", pose=UP), d("remy", "pop", "w14"), d("kai", "pop", "w15"), d("rosa", "pop", "w16"), d("milo", "pop", "w17"),
      d("remy", "face", "w14", face="joy"), d("kai", "face", "w14", face="joy"), d("ben", "hop", "w15"), d("zoe", "hop", "w16")],
     [s("ben", 0, "wide", 15, pose_at="w3+0.05"), s("zoe", "w4", "wide", -15, pose_at="w5+0.4"), s("theo", "w6", "medium", 0), s(["remy", "theo", "kai"], "w12", "wide", 0, "high")], life=(0, 0))
beat("Now everybody had a team. Everybody except the principal.",
     {"theo": [-2, 0.5, -5], "lily": [2, 0.5, 5], "ben": [-6, -1, -10], "zoe": [6, -1, 10], "remy": [-4, -4, 0], "kai": [4, -4, 0], "principal": [13, 0.5, 10]},
     [d("theo", "hop", "w2"), d("lily", "hop", "w3"), d("theo", "face", face="joy"), d("lily", "face", face="joy"), d("ben", "hop", "w1"), d("zoe", "hop", "w2"), d("remy", "pose", "w3", pose=UP, face="joy"), d("kai", "pose", "w3", pose=UP, face="joy"),
      d("principal", "face", face="sus"), d("principal", "look", "w6", turn=40), d("principal", "look", "w8", turn=-30), d("principal", "face", "w8", face="worried")],
     [s(["ben", "theo", "lily", "zoe"], 0, "wide", 0, world_az=True), s("principal", "w5", "medium", 0), s("principal", "w8", "close", 10)], life=(0, 0))
beat("He looked down. \"Um... pick me?\"", {"principal": [0, 0.5, 0], "theo": [-6.5, -1, -40], "lily": [6.5, -1, 40]},
     [d("principal", "look", "w1", nod=30), d("principal", "sink", "w2", to=1.6, dur=0.4, slam=True), d("principal", "face", "w2", face="shock"), d("principal", "look", "w3-0.1", nod=0),
      d("principal", "wave", "w3+0.2", face="worried"), d("principal", "sink", "w5+0.6", to=8.5, dur=0.4, slam=True)],
     [s("principal", 0, "medium", 10), s("principal", "w3-0.1", "close", -8), s("principal", "w5+0.35", "medium", 0, "high", pose_at="w5+0.45")], life=(0, 0))
cast = {k: k for b in B for k in b["place"]}
json.dump(dict(cast=cast, belly=False, beats=B), open(os.path.join(D, "plan.json"), "w"), indent=1)
