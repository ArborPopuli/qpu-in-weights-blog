# 2026 年 11–12 月密码学进展简报（AI × 量子密码学）—— 与我们的启发式线的关系

核实时间：2026-12-20。来源见文末。

## 时间线（已核实要点）

### 1. 2026-11-30：Anthropic 四篇格密码论文（AI 发现）
- 主论文：*Galactic quasi-polynomial quantum algorithms for integral and module lattices*
  （github.com/anthropics/formal-math/tree/main/lattices）
- 对象：power-of-two cyclotomic rings 上的 Module-LWE、Module-SIS（小 module rank）、NTRU 密钥恢复
- 算法**只在量子计算机上运行**，复杂度 quasi-polynomial（介于多项式与指数之间）
- **"galactic"**：只在 ring degree n 天文大时才有渐近优势；对 ML-KEM / ML-DSA 的真实参数（n=256），
  需 >2^1000 次量子操作，比现有攻击慢得多 → 无实际威胁
- 证明用 **Lean 4** 机器验证；仓库称结果由内部 Claude 模型发现
- 另外三篇 companion papers 反而加强无序 LWE/SIS 的经典归约基础
- 细节未读原文时不要引用具体算法名；以上来自 PQShield 分析与官方 README

### 2. 2026-07-28：Claude Mythos Preview 的密码分析（前情）
- HAWK 签名（NIST 附加签名第三轮候选）：发现 lattice 的 nontrivial automorphism →
  effective keysize 减半，HAWK-256 从 ~2^64 降到 ~2^38；约 60 小时、~$100k API
- 7-round AES：Möbius Bridge（对猜测不变的 fingerprint）→ 比此前最佳 200–800×
- 后续：13-round LEA、6-round Serpent 等
- 都是 reduced-round / 候选方案，不影响生产系统

### 3. 2026-12-01~03：NSA / ONCD / CISA 的 PQC advisory
- NSA "immediately accelerate" 迁移 PQC；称 "Frontier SI companies" 近期披露了影响
  **一些目前在使用中**的密码系统的发现
- advisory 清单要排查："elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA"
- Filippo Valsorda 解读：这等于点名 **256-bit 椭圆曲线（P-256、X25519/Ed25519）很可能已被削弱/攻破**，
  且很可能是**经典攻击**（不是量子）；RSA、P-384 可作 interim
- 同日 ONCD/NSA/CISA joint statement：不构成"immediate and widespread threat"
- 此后：Chrome/Edge 宣布 2027-03 起对 ECDSA P-256 CA 证书警告/不信任；
  Microsoft 2027-02 移出 P-256 根证书；Cloudflare 把 PQC 期限 2029→2027 底；
  Mozilla：假设至少一种广泛部署的非对称密码已在国家行为体能力范围内

### 4. 2026-12-05~07：OpenAI + Anthropic 确认 + 行业反应
- OpenAI、Anthropic 各自确认用内部未公开模型独立发现**现有密码学的数学弱点**
  （与 11-30 的格密码论文无关；不影响 NIST 的 PQC 标准 / ML-KEM、ML-DSA）
- 两家把 PQC 迁移 deadline 提前到 2027 上半年
- 未点名受影响算法；行业公告指向 P-256
- 据报道（Reuters）：NSA 在考虑限制 AI 辅助密码学研究；Google/OpenAI/Anthropic 已暂停相关工作

## 对「启发式搜索 / 指标 / all-at-once」这条线的参考

1. **指标 = 可验证的 certificate（Lean 4）**
   Anthropic 的证明是机器检查的。启示：搜索的"指标"最好是一个 verifier（判定性证明/可复现证书），
   而不是可以被 hack 的 loss。
   （我们 toy 里 cheap proxy 与真实 finetune loss 的 Spearman 仅 ~0.15–0.37。）

2. **"galactic" 警告：渐近 ≠ 实际**
   Anthropic 明确说只在 n 天文大时占优；真实参数反而更慢。
   启示：指标必须在**真实规模**上量，不能只报 toy / asymptotics。

3. **对称性 / 不变量是压缩指数空间的方式**
   HAWK 的突破口是 hidden automorphism；Möbius Bridge 找的是对猜测不变的 fingerprint。
   启示：结构搜索里可以 quotient 对称群（例如隐层单元置换对称 → 只搜 orbit 代表），
   或找 score 的不变量维度。这是 "all-at-once" 的另一种入口：group averaging。

4. **AI 做研究的工作流 = heuristic search loop**
   literature review → 提假设 → 计算验证 → 形式化 → 人类复核；多 agent，60h/$100k。
   对应我们的 "propose → verify → refine"。

5. **结构化既给效率也给攻击面**
   module lattice 的代数结构让密钥更小、运算更快，也给了攻击者可乘之机。
   对应结构搜索里的 trade-off：更结构化 = 搜索空间更小，也可能被 exploit。

## 来源

- https://www.csoonline.com/article/4256210/nsa-urges-immediate-post-quantum-shift-after-ai-labs-report-cryptography-breakthroughs.html
- https://www.scientificamerican.com/article/anthropic-ai-challenges-the-math-behind-quantum-safe-encryption/
- https://pqshield.com/publications/did-anthropic-break-pqc-no-far-from-it-and-here-is-why/
- https://www.anthropic.com/research/discovering-cryptographic-weaknesses
- https://words.filippo.io/nsa-advisory/
- https://www.securityweek.com/openai-anthropic-confirm-cryptographic-flaws-as-browsers-move-away-from-p-256/
- https://github.com/anthropics/formal-math/tree/main/lattices
