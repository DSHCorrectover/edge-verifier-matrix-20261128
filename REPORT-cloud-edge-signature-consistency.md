# 云-边-端签名一致性判定：首次实弹结果（2026-11-28）

**结论一句话：云端签好的 Ed25519 收据，到 ESP32 级边缘栈不是「验得不一样」，而是「默认根本没有验签器」。**

## 实验设置
- **云端栈**：python-cryptography（真实云服务常用）@ 沙箱
- **边缘栈**：mbedTLS 3.6.2（Mbed-TLS 官方源码 v3.6.2 tag，ESP32/ESP-IDF 生态同源）@ 隔离云电脑 VM，含完整源码符号级检查
- **向量**：verifier-divergence-corpus spec v1.1，11 条 small-order/zero-key 伪造向量（order-1/2/4/8 + non-canon 变体，SHA-256 manifest 锁）

## 结果矩阵

| 向量类别 | python-cryptography（云） | mbedTLS 3.6.2 核心（边） |
|---|---|---|
| order-1 | **ACCEPT** | — |
| order-2 | **ACCEPT** | — |
| order-4 ×3 | 1 reject / 2 **ACCEPT** | — |
| order-8 ×4 | 1 **ACCEPT** / 3 reject | — |
| order-1 non-canon | **ACCEPT** | — |
| order-4 non-canon | 1 reject / 1 **ACCEPT** | — |
| **合计** | **6/11 吞伪造** | **0/11 可验——验签器不存在** |

- 云侧：python-cryptography 吞下 11 条伪造中的 6 条（51.5%）。
- 边侧：`grep -rli ed25519 mbedtls-3.6.2/{library,include}/` → **0 个实现文件命中**（仅 1 个无关生成文件）。Ed25519/PureEdDSA 在 3.x 时代被拆出核心库，进 TF-PSA-Crypto 独立仓——默认 ESP-IDF 构建链不带。PSA API 实测：`psa_import_key(ED25519_PUBLIC_KEY)` → `INVALID_ARGUMENT / NOT_SUPPORTED`。

## 判定意义（三档失效）
1. **divergent**（已知）：同一签名跨实现结论不同（noble 11/11 吞 vs Go/openssl 各异）。
2. **divergent-with-partial-accept**（今日新增实弹）：云栈吞 6/11 伪造——攻击者挑实现即可伪造通过。
3. **verifier-absent**（今日世界级发现）：边缘执行体连验证能力都没有——云 Agent 的签名指令（x402 付款→开锁/动电机）到达物理执行层时，"verified"这一态**在边缘不存在**。攻击者无需伪造，只需把指令送到一个不验签的端点。

## 数据资产增量
- 场景新增（入数据集登记描述）：*具身智能硬件准入控制：云-边-端架构中验证云端 Agent 下发的加密指令在 IoT 节点解析的一致性，防止因加密库缺失/分歧导致物理设备失控。*
- `edge-verification/edge-verifier.c`：PSA 直用 API 验签器（C，无外部依赖），可烧录 ESP32 实机复跑。
- 工件：`vectors_flat.txt` 生成器 + 全套构建脚本（云电脑 VM 会话 s-04pomilmoc5zujatx 留档）。

## 复现
```
git clone https://github.com/DSHCorrectover/verifier-divergence-corpus && ./run-all.sh   # 云侧
gcc -I<tf-psa-crypto>/include edge-verifier.c -ltfpsacrypto -o edge-verifier && ./edge-verifier  # 边侧（TF-PSA-Crypto 1.x+）
```

*Guigui Wang, Correctover (AI Reliability) — draft-correctover-ccs rev10 (IETF) · 上海知产局数据产权登记 202611230000004*
