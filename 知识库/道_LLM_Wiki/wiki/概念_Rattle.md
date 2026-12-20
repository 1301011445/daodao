---
标题: Rattle
标签: [概念, 编程语言, 形式化验证, Anthropic, Agent-Skill]
来源: [raw/Rattle_学习笔记_20261219.md]
更新: 2026-12-19
---

**是什么**：Anthropic 2026-12-17 挂上 GitHub（`anthropics/rattle`，Apache-2.0）的 Rust-like、依赖类型编程语言，自称研究预览——「Not maintained and not accepting contributions」、未做安全审计、不得用于部署或验证不可信代码。2026-12-19 19:10 抓仓库页 `stargazerCount=15060`（用户截图 06:47 时 8.6k）；媒体「吞掉 Rust / 编译快 10 倍 / 100 毫秒」是目标而非已证结果。

**三件套**：`rattle/`（语言、编译器、程序逻辑、标准库、示例）、`antt/`（AnTT 证明助手，笛卡尔立方类型论、Agda-like）、`x86-model/`（x86 + Linux 进程形式化模型，Lean 与 AnTT 双版）。函数写 `requires`/`ensures` 契约（AnTT 语法），契约提升为 MIR 上证明义务，经验证后端降到 x86-64 Linux 可执行文件。三条目标：正确性证到可执行文件字节；debug 构建比 Rust 快 10 倍、增量 <100ms；O3 后端对标 LLVM O3。

**信任边界（THREAT_MODEL）**：信任 AnTT 内核/elaborator/缓存、前端（源码→MIR 属信任非证明）、定义与标准库契约、机器模型、driver、`rattle` 可执行文件本身（未验证，静态链 AnTT+musl）、Bazel 与缓存；借用检查器和证明生成器**不**在信任基内。已验证构建保证任意输入与调度下无 UB、满足 `main` 契约、total 时终止；但栈溢出立即满足任何契约、资源耗尽仍可中止、不承诺时间/内存/侧信道、FFI 契约是公理。`rattle build --unproved` 无任何保证。

**门槛与缺口**：写程序需 x86-64 Linux+AVX2、16GiB 内存、约 10GB 盘、gcc、Bazelisk；源码自举需 rustup、32GiB 内存、12 核 4–6 小时；测试另需 100GB 盘。GUIDE 列 7 条缺口：无 `asm!`/过程宏/构建脚本/包管理器，标准库缺 mmap·io_uring，多数库模块无功能契约，FFI 未验证，证明生成不完整，泛型缺编译期检查，无行号调试信息。**对「道」不适用**（只支持 x86-64 Linux，不能验证 WinForms/C#）；可借三点：先查免责与信任边界再谈采用、契约+证据+禁止弱化、给 AI 的 Skill 写红线（`skills/rattle/SKILL.md` 原话「Never get a pass by weakening a contract…」）。

**判据 `Rattle体检.py`（R1–R10）真跑**：`RATTLE|checks=10|pass=9|fail=1|FAIL|stars=15060|ram=3.9|disk=9.7`——R1–R8、R10 PASS；**R9 FAIL**：云主机 2 核/3.9GiB 内存/根分区 9.7GB，低于 16GiB/10GB 门槛，未编译、未运行任何 `.rt`，性能宣称均为官方自述未复现。与 [[概念_编译式知识库]] 同属「让 LLM 产出可信」路线；道的判据脚本传统见 [[概念_每帧分配与画刷复用]]，知识库现状见 [[实体_道知识库]]。

**判据 v2.0（2026-12-19 19:16 优化）**：自抓取 `--fetch`（6 份原文与缓存逐字节一致，星标 15060→15111）、G3 只在 Goals 段认 aims for 措辞、G4 解析 What is trusted 7/7、G9 报出缺 [RAM<16GiB,盘<10GB,无bazel,无rust工具链]、门(G1–G9)与信息项(I1–I2)分层、`--selftest` 10/10 PASS、`--json` 输出且两次结果逐字节一致。真跑：`RATTLE|gates=9|pass=8|fail=1|FAIL|stars=15060`。
