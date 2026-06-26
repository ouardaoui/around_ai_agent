import math

logits = [3.0, 2.5, 1.8, 1.2, 0.9, 0.5, 0.2, -0.3, -0.8, -1.5]
temp = max(1.5,1e-8) 
scaled = [l / temp for l in logits]

max_l = max(scaled)
exp_l = [math.exp(l - max_l) for l in scaled]
total = sum(exp_l)
probs = [e / total for e in exp_l]
print(probs)
indexed = sorted(enumerate(probs), key=lambda x: -x[1])
print(indexed)
keep = {i for i, _ in indexed[:4]}
print(keep)