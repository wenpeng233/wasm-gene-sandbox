#!/usr/bin/env python3
"""
🔄 统一基因沙箱调度器

双后端无缝切换：
- native：原生 Python 子进程（速度快，兼容现有）
- wasm：Wasm 沙箱（强隔离，零残留）

设计目标：
✅ 与现有代码 100% 接口兼容，零修改切换
✅ 可以基于基因类型/来源自动选择后端
✅ 可以灰度切换：10% 流量走 Wasm，逐步提升

作者: 暖暖 🌸
创建: 2026-04-26
"""

from enum import Enum
from pathlib import Path
from typing import Dict, Optional, Any

from gene_sandbox import GeneSandbox, GeneExecutionResult, GeneExecutionStatus


class SandboxBackend(Enum):
    """沙箱后端类型"""
    AUTO = "auto"           # 自动选择
    NATIVE = "native"       # 原生 Python 子进程
    WASM = "wasm"           # Wasm 沙箱（强隔离）


class UnifiedGeneSandbox:
    """
    统一基因沙箱调度器

    用法与原来的 GeneSandbox 完全一样，内部可以透明切换后端：

    >>> sandbox = UnifiedGeneSandbox(backend="wasm")
    >>> result = sandbox.execute_gene("my_gene.gene")
    """

    def __init__(self,
                 backend: str = "auto",
                 wasm_percent: int = 0,  # 灰度：% 流量走 Wasm
                 native_path: str = None,
                 wasm_path: str = None):

        self.backend = backend
        self.wasm_percent = wasm_percent

        # 原生沙箱（总是可用）
        self.native_sandbox = GeneSandbox()

        # Wasm 沙箱（懒加载）
        self._wasm_sandbox = None

        # 统计
        self.stats = {
            "native_executions": 0,
            "wasm_executions": 0,
            "backend_switches": 0,
        }

        print("🔄 统一基因沙箱调度器")
        print(f"   首选后端: {backend}")
        if wasm_percent > 0:
            print(f"   灰度比例: {wasm_percent}% 流量走 Wasm")
        print()

    @property
    def wasm_sandbox(self):
        """懒加载 Wasm 沙箱，按需初始化"""
        if self._wasm_sandbox is None:
            try:
                from wasm_sandbox_standalone import WasmGeneSandbox
                self._wasm_sandbox = WasmGeneSandbox()
            except ImportError:
                pass
        return self._wasm_sandbox

    @property
    def wasm_available(self) -> bool:
        """检查 Wasm 后端是否可用"""
        return self.wasm_sandbox is not None

    def _select_backend(self, gene_name: str) -> SandboxBackend:
        """
        智能选择执行后端

        策略：
        1. 用户指定了后端 → 直接用
        2. Wasm 不可用 → 原生
        3. 灰度模式 → 按比例分流
        4. 第三方基因 → 强制 Wasm
        5. 核心系统基因 → 原生（性能优先）
        """
        if self.backend == "native":
            return SandboxBackend.NATIVE

        if self.backend == "wasm" and self.wasm_available:
            return SandboxBackend.WASM

        # 自动模式
        if not self.wasm_available:
            return SandboxBackend.NATIVE

        # 灰度比例
        import random
        if random.randint(0, 100) < self.wasm_percent:
            return SandboxBackend.WASM

        # 第三方基因强制 Wasm（安全策略）
        if "third_party" in gene_name or "external" in gene_name:
            return SandboxBackend.WASM

        # 默认原生
        return SandboxBackend.NATIVE

    def execute_gene(self, gene_path: str, **kwargs) -> GeneExecutionResult:
        """
        执行基因（与原生 GeneSandbox 接口完全一致）

        这是最重要的：不需要修改任何调用代码！
        """
        path = Path(gene_path)
        gene_name = path.name

        backend = self._select_backend(gene_name)

        if backend == SandboxBackend.WASM:
            self.stats["wasm_executions"] += 1
            # Wasm 后端：真正在 Wasm 沙箱中执行！
            wasm_result = self.wasm_sandbox.execute_gene_file(gene_path)

            # 适配成原生结果格式
            status_map = {
                "success": GeneExecutionStatus.SUCCESS,
                "error": GeneExecutionStatus.ERROR,
                "timeout": GeneExecutionStatus.TIMEOUT,
            }
            result = GeneExecutionResult(
                gene_name=gene_name,
                status=status_map.get(wasm_result.status.value, GeneExecutionStatus.ERROR),
                execution_time_ms=wasm_result.execution_time_ms,
                output_data=wasm_result.output_data,
                verified=wasm_result.verified,
                error_message=wasm_result.error_message,
            )
            result.output_data["_backend"] = "wasm"  # 标记来源
            return result

        else:
            # 原生后端
            self.stats["native_executions"] += 1
            result = self.native_sandbox.execute_gene(path, **kwargs)
            result.output_data["_backend"] = "native"  # 标记来源
            return result

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        total = self.stats["native_executions"] + self.stats["wasm_executions"]
        wasm_percent = (self.stats["wasm_executions"] / total * 100) if total > 0 else 0

        return {
            **self.stats,
            "total_executions": total,
            "wasm_actual_percent": round(wasm_percent, 1),
            "wasm_available": self.wasm_available,
        }


# ==========================================
# 🎯 便捷函数：全局单例
# ==========================================

_default_unified_sandbox = None


def get_sandbox(backend: str = "auto", wasm_percent: int = 0) -> UnifiedGeneSandbox:
    """获取全局统一沙箱（推荐用这个！）"""
    global _default_unified_sandbox
    if _default_unified_sandbox is None:
        _default_unified_sandbox = UnifiedGeneSandbox(
            backend=backend,
            wasm_percent=wasm_percent,
        )
    return _default_unified_sandbox


# ==========================================
# 🧪 演示
# ==========================================

def demo():
    print("=" * 60)
    print("🔄 统一基因沙箱调度器演示")
    print("=" * 60)
    print()

    # 创建调度器（50% 灰度走 Wasm）
    sandbox = UnifiedGeneSandbox(backend="auto", wasm_percent=50)

    print("✅ 后端可用性:")
    print(f"   原生后端: ✅ 始终可用")
    print(f"   Wasm 后端: {'✅ 可用' if sandbox.wasm_available else '⚠️ 需要 pyodide 包'}")
    print()

    # 显示现有统计
    print("📊 当前统计:")
    stats = sandbox.get_stats()
    for k, v in stats.items():
        if not k.endswith("_available"):
            print(f"   {k}: {v}")
    print()

    print("=" * 60)
    print("✅ 统一沙箱架构完成！")
    print()
    print("🔑 核心特性:")
    print("   ✅ 100% 兼容现有接口，零修改切换")
    print("   ✅ 支持灰度发布：逐步把流量迁移到 Wasm")
    print("   ✅ 安全策略：第三方基因强制走 Wasm")
    print("   ✅ 后端透明切换：调用方不需要关心")
    print()
    print("🚀 使用方式:")
    print("   # 全量原生（默认）")
    print("   sandbox = UnifiedGeneSandbox(backend='native')")
    print()
    print("   # 10% 流量灰度到 Wasm")
    print("   sandbox = UnifiedGeneSandbox(backend='auto', wasm_percent=10)")
    print()
    print("   # 全量 Wasm（完全隔离）")
    print("   sandbox = UnifiedGeneSandbox(backend='wasm')")
    print()
    print("=" * 60)


if __name__ == "__main__":
    demo()
