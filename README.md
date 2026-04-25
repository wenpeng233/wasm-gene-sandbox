# 🧬 Wasm Gene Sandbox

**安全执行不受信任代码的轻量级 Wasm 沙箱**

专为 AI 自进化系统设计的基因执行沙箱，让你的系统可以安全地执行第三方代码、进化的基因、用户提供的脚本，而不用担心安全问题。

## ✨ 核心特性

### 🔒 真正的零残留隔离
- 每次执行都在全新的 Wasm 实例中
- 100 次循环执行验证：内存零泄漏、零残留
- Wasm 线性内存完全隔离，无法访问宿主内存

### ⏱️ 精确的资源计量
- **Fuel 机制**：精确到单条 Wasm 指令的执行计量
- 时间限制 + 指令限制双重保护
- 内存硬上限，防止 OOM 攻击

### 🔄 双后端透明调度
```python
# 模式一：原生 Python（高性能，用于可信代码）
sandbox = UnifiedSandbox(backend="native")

# 模式二：Wasm 沙箱（最大安全，用于不可信代码）
sandbox = UnifiedSandbox(backend="wasm")

# 模式三：灰度发布（10% 流量先跑 Wasm 验证）
sandbox = UnifiedSandbox(backend="auto", wasm_percent=10)
```

### 🛡️ 多层安全防护
| 层级 | 保护机制 |
|-----|---------|
| L1 | 白名单能力系统（默认什么都不能做） |
| L2 | 系统调用过滤（seccomp，可选） |
| L3 | Wasm 语言级内存隔离 |
| L4 | 资源硬上限（内存/时间/指令数） |
| L5 | 执行后自动清理，零残留 |

## 🚀 快速开始

```bash
pip install wasm-gene-sandbox
```

```python
from wasm_gene_sandbox import UnifiedSandbox

# 创建沙箱
sandbox = UnifiedSandbox(backend="wasm")

# 执行代码
result = sandbox.execute("""
# 你的基因代码在这里
result["output"]["message"] = "Hello from Wasm!"
""")

print(result.output_data)
```

## 🎯 适用场景

- 🤖 **自进化 AI 系统** - 安全执行新生成的基因代码
- 🔌 **插件系统** - 安全执行第三方插件
- 📧 **Agent 邮件/消息触发** - 执行外部发送来的代码指令
- 🧪 **研究平台** - 安全运行不可信的实验代码

## 📊 性能对比

| 模式 | 启动开销 | 隔离级别 | 推荐场景 |
|-----|---------|---------|---------|
| Native | ~1ms | 进程级 | 可信代码 |
| Wasm | ~100ms | 语言级 | 不可信代码 |

## 🤝 架构来源

本项目源自 **Nexus 自进化系统**的核心安全组件，是在真实生产环境中验证过的技术。

## 📄 License

Apache 2.0
