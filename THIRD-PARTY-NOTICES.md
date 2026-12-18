# 第三方说明

- StarUML：商标及程序属于其权利人；从清单记录的 [原厂下载入口](https://staruml.io/download/) 获取，适用 [原厂许可证](https://staruml.io/legals/license/)。本项目 MIT 不取代该协议，也不代表厂商批准汉化。
- Windows 解压依赖：[7-Zip](https://www.7-zip.org/)，需用户自行准备配套的 `7z.exe` 和 `7z.dll`；本发布包不再分发其二进制。
- [Python](https://www.python.org/downloads/) 3.10+ 为基础工具；本包仅使用标准库，不自动安装到系统。
- Linux 库及字体通过已有 Ubuntu 24.04 软件源取得并解压到项目内，不执行 sudo 或系统安装。依赖清单位于各 Linux 配置包 `profiles/dependencies.json`。下载收据记录实际文件哈希；系统软件源及基础库版本会影响结果。
- WenQuanYi Micro Hei：保留 Ubuntu 字体包中的版权、Apache-2.0 / GPL 与字体例外说明。V8 导出兼容字体保留字形和度量，仅调整字体名称与容器校验和，随生成结果保留源字体版权、Apache-2.0 文本及修改说明。它不是商业 Helvetica 字体。
- Liberation / DejaVu：使用原 Ubuntu 包附带的版权与许可证，记录保留在项目依赖目录。本项目许可证不替代这些许可证。

发布 ZIP 不包含上述第三方二进制或字体。任何自行再分发附加文件的行为须另外遵守其许可证。
