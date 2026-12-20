# task 34: 上轮三步逐项执行

1) **flag-oracle 修复入预印本** -> 新增 §12.4 "Weight-space programming (WSP) angle:
   a clean-oracle fix for parameter-grid search"
   - 含 task_32 的失败（纠缠 oracle, 0.125->0.394->0.352->0.073）
   - 含 task_33 的修复（flag + phase kickback）与 sin^2 表
   - 含 honest boundary（O(K) oracle 构造; amplitude estimation 只给 scalar）
   - 引 2606.08690 / 2604.09869 / 1711.00465
2) **qiskit 基线** -> 再次确认不可得: DNS fail (offline)。改为补强独立验证:
   - 新增 full-circuit dense-unitary 检查 (complex128 全 U, 6q 24 门) -> max diff 1.19e-7
   - 写入 §12.1 并注明 qiskit re-check 结果
3) **trained nanoGPT 入预印本** -> §6 加一句指向 §12.2 (trained 版: loss 3.4->0.845,
   grafted QPU 4.49e-9)

其他: numbers CSV 加到 32 行; 重建 PDF (64.9KB); 重打 zip.
