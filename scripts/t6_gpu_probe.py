import sys, time, torch, numpy as np
sys.path.insert(0, "/root/P/SKUBA/skuba-doorbell/src")
from doorbell.student import Student
S = Student(sys.argv[1], None, "cuda:0").train()
opt = torch.optim.AdamW(S.parameters(), 1e-4); x = torch.randn(64, 160000).cuda() * 0.1
for i in range(13):
    if i == 3: torch.cuda.synchronize(); t = time.time()
    z = S.frame_z(x); loss = z.mean(); opt.zero_grad(); loss.backward(); opt.step()
torch.cuda.synchronize(); print("train step bs64 10 s: %.3f s" % ((time.time() - t) / 10), "mem GB", torch.cuda.max_memory_allocated() / 1e9)
S.eval(); X = np.random.randn(600 * 16000).astype(np.float32) * 0.1
S.stream(X[:50 * 16000]); torch.cuda.synchronize(); t = time.time(); S.stream(X); torch.cuda.synchronize(); print("stream 600 s W=10: %.2f s" % (time.time() - t))
