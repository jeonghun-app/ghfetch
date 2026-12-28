import hashlib, json, sys

init = json.load(open(sys.argv[1]))
a2 = sys.argv[2]
pc = json.loads(a2) if a2.startswith('{') else json.load(open(a2))
chals = init['challenges']
n = init['nLeadingZerosRequired']
g = -(-n // 4)
limit = 2 ** (4 * g - n)
answers = []
for e in chals:
    a = 0
    while True:
        if int(hashlib.sha256((str(a) + e).encode()).hexdigest()[:g], 16) < limit:
            answers.append(a)
            break
        a += 1
pc['answers'] = answers
print(json.dumps(pc))
