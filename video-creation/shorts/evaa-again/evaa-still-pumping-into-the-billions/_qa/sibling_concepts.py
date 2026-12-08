import json, os
for it in json.load(open("evaa-8-dollars-lab-kept-going/broll-images.json", encoding="utf-8")):
    print(os.path.basename(it["file"]), "|", it["beat"][:50], "|", it["prompt"][100:300].replace("\n", " "))
