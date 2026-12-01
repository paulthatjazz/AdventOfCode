r = open("input.txt", "r")
ids = []

for line in r:
    ids.append(line.strip())

ids_n = set(ids)
ids_c = []

for i in ids_n:
    c = ids.count(i)
    ids_c.append({"id": i, "count": c})

top_3 = sorted(ids_c, key=lambda x: x["count"], reverse=True)[:3]
bottom_3 = sorted(ids_c, key=lambda x: x["count"])[:3]

t = int(top_3[0]["id"]) * int(top_3[1]["id"]) * int(top_3[2]["id"])
b = int(bottom_3[0]["id"]) * int(bottom_3[1]["id"]) * int(bottom_3[2]["id"])

print('Top 3 IDs (', top_3[0]["id"], top_3[1]["id"], top_3[2]["id"], ') multiplied: ', t)
print('Bottom 3 IDs (', bottom_3[0]["id"], bottom_3[1]["id"], bottom_3[2]["id"], ') multiplied: ', b)

