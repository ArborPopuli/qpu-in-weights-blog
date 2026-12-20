# Round 2: 速度 / 规模 / 能力 继续提升

## 速度（负面结果）
- sweep fusion: 相邻两个 1q 门合成一次遍历 -> n=20 96门 21.1 -> 22.4 ms (0.94x)
  原因：4 个地址跨度大，cache 局部性变差
- (先前) circuit-level driver 3.8 us 仍是最快

## 规模
- Clifford n=10000, G=10000: **1.27 s**
- sparse n=64, G=96: support 2,097,152, **0.10 s**（需 uint64 idx！）
- n=32: 单块 16GiB 分配 MemoryError；4×8.6GB 分块尝试被安全审查拦（未跑）

## 能力
- Deutsch–Jozsa (n=4): constant p0=0.9999998; balanced p0=4e-68
- Bernstein–Vazirani: P(s)=0.9999998 (s=1011, 100111)
- dephasing p=0.2: <X>=0.581 (理论 0.6)
- readout error 0.1 on |1>: P(read 0)=0.105
