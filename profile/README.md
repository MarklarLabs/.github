<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../docs/assets/brand/marklarlabs-lockup-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="../docs/assets/brand/marklarlabs-lockup-light.png">
    <img alt="Marklar Labs" src="../docs/assets/brand/marklarlabs-lockup-dark.png" width="440">
  </picture>
</p>

<p align="center">
  <strong>Keeping Darwin alive outside the Apple Silicon walled garden — a frontier experimental lab extending Hackintosh lifespan on abandoned x86 silicon.</strong>
</p>

<p align="center">
  English | <a href="#简体中文">简体中文</a> · <a href="../CHARTER.md">Engineering & Clean-Room Charter</a>
</p>

After `macOS 26`, Apple officially drops `x86_64` platform support, while its built-in AMD graphics stack has remained frozen at RDNA 2. Traditional Hackintosh binary patching hits a hard physical wall at both boundaries.

Named after the PowerPC-era skunkworks effort that first brought Mac OS X onto generic PCs, **Marklar Labs** picks up that mission in reverse. Outside the Apple Silicon walled garden, we build clean-room kernel and runtime hosting for unmodified `arm64e` `macOS 27+` (`Galaxite` and the `Darwin*` substrate), modern BootKC GPU drivers for `x86_64` systems (`GarnetRadeonX9000`, `GarnetAPU`), and direct C++20 `AIR → NIR` Metal shader compilers (`NativeMetal-AMD`, `NativeMetal-Intel`) to extend the lifespan of Hackintosh on abandoned x86 silicon.

## Engineering Pillars & Repository Matrix

| Domain | Repository | License | Scope & Architecture |
| --- | --- | --- | --- |
| **arm64e Host Stack** | **`MarklarLabs/Galaxite`** | `MIT` (`darwin-ko`: `Dual MIT/GPL-2.0`) | Flagship system orchestrator for running unmodified `arm64e` `macOS 27+` on `x86_64` Linux: verified `fs-verity` `EROFS` IPSW image assembly, `XFS` `FICLONE` atomic rollback, and desktop session integration. |
| **RDNA 4 Bare-Metal GPU** | **`MarklarLabs/GarnetRadeonX9000`** | `MIT` | Full-SIP BootKC graphics, display, compute, audio, and video stack for AMD Radeon RX 9000 (`RX 9070 XT`, `RX 9070`, `RX 9070 GRE`, `RX 9060 XT`) on `x86_64` `macOS 26` — DCN 4.01, VCN 5.0, Metal 2/3/4, GFX12 WMMA, FSR, and `GarnetRecover.efi`. |
| **RDNA 2 APU Graphics** | **`MarklarLabs/GarnetAPU`** | `MIT` | Full-SIP BootKC iGPU driver for AMD Radeon `610M` (`1002:164E` / `13C0` / `1506` across Ryzen 7000/9000 & Mendocino) on `x86_64` `macOS 26` — 44-bit DDR5 dynamic UMA, DCN 3.1, VCN 3.1, AV1/VP9 `MediaExtension`, and `GarnetAPURecover.efi`. |
| **AMD Metal Compiler** | **`MarklarLabs/NativeMetal-AMD`** | `BSD-2-Clause-Patent` + `MIT` | OS-agnostic C++20 `AIR → Mesa NIR → ACO` native Metal shader compiler targeting RDNA 2–4 (`GFX10.3–GFX12` ISA & WMMA) with zero `SPIR-V`, zero `libLLVM`, and zero Linux DRM header dependencies. |
| **Intel Metal Compiler** | **`MarklarLabs/NativeMetal-Intel`** | `BSD-2-Clause-Patent` + `MIT` | OS-agnostic C++20 `AIR → Mesa NIR` native Metal shader compiler spanning 7 Intel GPU generations (`GFX9` Skylake through `Xe2`, `Xe3` Panther Lake, and `Xe3P` Nova Lake via `brw` + `jay`) behind a pure POD C ABI (`libnativemetal_intel.so`). |
| **Kernel & AOT Runtime** | **`MarklarLabs/DarwinLinux`** *(planned split)* | `MIT` + `Dual MIT/GPL-2.0` | Thin out-of-tree `darwin.ko` IPC/Mach-port & `IOSurface` kernel substrate, LLVM-backed `arm64e → x86_64` static AOT + tier-1 JIT (`a64core` / `a64aot` / `a64runtime`), dual-sealed dyld shared cache loader (`libdarwin_unix.so`), and native `x86_64` `SUD` execution (`Zero-Rust`, `Zero-CMake`). |
| **Coprocessors & Host GPUs** | **`MarklarLabs/DarwinIOP`** *(planned split)* | `MIT` | User-space `Apple*IOP` coprocessor daemons (`sepd`, `dcpd`, `smcd`, `darwind`, `hidd`, `audiod`, `camerad`, Intel NPU `aned`, `corefpd`), 47-bit virtual `AppleDART` IOVA domain, and unified host GPU backends (`xe.ko` + `i915.ko` softpin and `amdgpu`). |
| **Darwin Guest Suite** | **`MarklarLabs/DarwinGuest`** *(planned split)* | `MIT` | Universal (`arm64e + x86_64`) guest integration bundles: `AppleGPUMetal.bundle`, CoreAudio HAL, `CMIOExtension`, Touch ID bridge, and guest control utilities. |

### Compiler Upstream & Cross-Account Topology

Both `MarklarLabs/NativeMetal-AMD` and `MarklarLabs/NativeMetal-Intel` consume the backend-neutral C++20 `MTLB`, bitcode, and `AIR → NIR` frontend maintained at **`InSnh-Gd/NativeMetal`**, forked under `BSD-2-Clause-Patent` from [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal).

## Clean-Room & Hardware Safety Principles

- **Strict Clean-Room & License Boundaries**: Zero decompiler output, zero leaked or unpublished proprietary source, and strict isolation from `GPL-3.0`, `APSL-2.0`, and non-commercial trees. GPU microcode is never committed as raw blobs in git history and is fetched from official `linux-firmware` manifests verified by SHA-256.
- **Host Isolation & Bare-Metal Escape Hatches**: Linux Ring-0 development runs inside isolated `qemu-kvm` testbeds without patching host kernels. Bare-metal macOS BootKC drivers ship read-only `-probe` modes, NVRAM-clean boot watchdogs, and standalone OpenCore `.efi` recovery tools.
- **Namespace Hygiene**: Host-side daemons, tools, and scrubbed diagnostic bundles use the `dev.marklarlabs.*` reverse-DNS namespace, while Darwin guest and kernel layers preserve native Apple class conventions.

Read the full rules in [`CHARTER.md`](../CHARTER.md).

---

## 简体中文

<p>
  <strong>在 Apple Silicon 围墙之外延续 Darwin 生命力——为被官方弃守的 x86 平台续写黑苹果寿命的前沿底层实验组织。</strong>
</p>

`macOS 26` 之后，苹果正式切断了对 `x86_64` 平台的官方支持；系统内置的 AMD 图形栈更早在 RDNA 2 世代便已停滞。依靠给官方驱动打二进制补丁的传统黑苹果路线，至此走到了物理尽头。

**Marklar Labs** 得名于早年将 Mac OS X 带上普通 PC 的地下跨架构工程。今天我们反向推进这一命题：在 Apple Silicon 的封闭围墙之外，通过承载未修改 `arm64e` `macOS 27+` 的 Linux 内核与运行时宿主体系（`Galaxite` 及 `Darwin*` 底座）、面向存量 `x86_64` 平台的现代 BootKC 显卡驱动（`GarnetRadeonX9000`、`GarnetAPU`），以及跳过 `SPIR-V` 转译、直通 AMD 与 Intel 全系现代硬件后端的 C++20 原生 `AIR → NIR` 编译器家族（`NativeMetal-AMD`、`NativeMetal-Intel`），在被官方弃守的 x86 硬件上继续拓展黑苹果的生命周期。

### 技术支柱与仓库矩阵

| 技术域 | 仓库路径 | 许可证 | 核心职责与架构边界 |
| --- | --- | --- | --- |
| **arm64e 跨架构宿主** | **`MarklarLabs/Galaxite`** | `MIT`（`darwin-ko` 为 `Dual MIT/GPL-2.0`） | 在 `x86_64` Linux 上原生承载未修改 `arm64e` `macOS 27+` 的旗舰系统编排仓：`fs-verity` `EROFS` IPSW 镜像构建、`XFS` `FICLONE` 原子回滚与完整桌面会话集成。 |
| **RDNA 4 独立显卡驱动** | **`MarklarLabs/GarnetRadeonX9000`** | `MIT` | 面向 `x86_64` `macOS 26` 的 AMD Radeon RX 9000 系列（`RX 9070 XT` / `9070` / `9070 GRE` / `9060 XT`）完整 SIP BootKC 图形、显示、计算、音频与视频编解码全栈驱动（DCN 4.01、VCN 5.0、Metal 2/3/4、GFX12 WMMA、FSR 与 `GarnetRecover.efi`）。 |
| **RDNA 2 核显驱动** | **`MarklarLabs/GarnetAPU`** | `MIT` | 面向 `x86_64` `macOS 26` 的 AMD Radeon `610M`（`1002:164E` / `13C0` / `1506`，覆盖 Ryzen 7000/9000 与 Mendocino）完整 SIP BootKC 核显驱动（44-bit DDR5 动态 UMA、DCN 3.1、VCN 3.1、AV1/VP9 `MediaExtension` 与 `GarnetAPURecover.efi`）。 |
| **AMD 原生 Metal 编译器** | **`MarklarLabs/NativeMetal-AMD`** | `BSD-2-Clause-Patent` + `MIT` | 操作系统无关的纯 C++20 `AIR → Mesa NIR → ACO` 原生 Metal 着色器编译器，支持 RDNA 2–4（`GFX10.3–GFX12` ISA 与硬件 WMMA），零 `SPIR-V`、零 `libLLVM`、零 Linux DRM 头文件依赖。 |
| **Intel 原生 Metal 编译器** | **`MarklarLabs/NativeMetal-Intel`** | `BSD-2-Clause-Patent` + `MIT` | 操作系统无关的纯 C++20 `AIR → Mesa NIR` 原生 Metal 着色器编译器，覆盖 Intel 7 代核心显卡与独显架构（`GFX9` Skylake 至 `Xe2`、`Xe3` Panther Lake 与 `Xe3P` Nova Lake，调度 `brw` + `jay` 后端），导出纯 POD C ABI（`libnativemetal_intel.so`）。 |
| **内核底座与翻译运行时** | **`MarklarLabs/DarwinLinux`** *(桌面稳定后拆出)* | `MIT` + `Dual MIT/GPL-2.0` | 树外轻量内核模块 `darwin.ko`（跨进程端口权限与 `IOSurface` 共享门禁）、`arm64e → x86_64` 静态 AOT + JIT 运行时（`a64core` / `a64aot` / `a64runtime`）、双密封 DSC 加载器 `libdarwin_unix.so` 与 `x86_64` `SUD` 直跑支持（100% `Zero-Rust` / `Zero-CMake`）。 |
| **协处理器与宿主 GPU** | **`MarklarLabs/DarwinIOP`** *(桌面稳定后拆出)* | `MIT` | 用户态 `Apple*IOP` 协处理器守护进程群（`sepd`、`dcpd`、`smcd`、`darwind`、`hidd`、`audiod`、`camerad`、Intel NPU `aned`、`corefpd`）、47-bit 虚拟 `AppleDART` IOVA 隔离域，以及双 KMD（`xe.ko` + `i915.ko` softpin）Intel 与 `amdgpu` 宿主图形后端。 |
| **Darwin 客户机组件** | **`MarklarLabs/DarwinGuest`** *(桌面稳定后拆出)* | `MIT` | Universal（`arm64e + x86_64`）客户机态桥接套件：`AppleGPUMetal.bundle`、CoreAudio HAL、`CMIOExtension`、Touch ID 桥接与系统控制工具。 |

### 编译器前端上游与拓扑

`MarklarLabs/NativeMetal-AMD` 与 `MarklarLabs/NativeMetal-Intel` 共同消费位于 **`InSnh-Gd/NativeMetal`** 的硬件无关 C++20 `MTLB` / Bitcode / `AIR → NIR` 通用前端（基于 `BSD-2-Clause-Patent` 许可衍生自 [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal)）。

### 洁净室与硬件安全准则

- **洁净室与许可证隔离**：严禁任何反编译伪代码、未公开私有头文件或泄露源码进入公开平台；严格隔离 `GPL-3.0`、`APSL-2.0` 及非商业限制代码。GPU 微码绝不以裸二进制入库，统一在构建期按 SHA-256 锁定拉取并校验官方 `linux-firmware`。
- **宿主机隔离与裸机逃生机制**：Linux 内核模块回归在隔离的 `qemu-kvm` 环境中执行，零宿主内核补丁侵入；所有物理机 macOS BootKC 驱动均内置只读 `-probe` 探测模式、不污染正常 NVRAM 的启动看门狗以及独立 OpenCore `.efi` 恢复工具。
- **命名空间边界**：仅宿主侧守护进程、工具链与脱敏诊断包使用 `dev.marklarlabs.*` 前缀；Darwin 客户机与内核层严格保持苹果原生类名约定。

完整规范请参阅 [`CHARTER.md`](../CHARTER.md)。
