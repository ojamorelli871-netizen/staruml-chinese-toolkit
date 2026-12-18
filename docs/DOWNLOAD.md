# 下载与校验

从本仓库 [Releases](https://github.com/ojamorelli871-netizen/staruml-chinese-toolkit/releases) 的 Assets 下载 `staruml-<版本>-<平台>-x64-setup.zip` 和 `SHA256SUMS.txt`。版本与平台必须完全一致；`reference.zip` 仅提供配置资料，没有安装入口。`staruml-repository-source.zip` 可用于审查与重建全部发布包。

Windows PowerShell 执行 `Get-FileHash -Algorithm SHA256 .\所下载的文件.zip`，Linux 执行 `sha256sum 所下载的文件.zip`，比对发布清单。解压后的 `SHA256SUMS.json` 由入口再次验证。清单是完整性证据，不是独立签名。

每个包的 INSTALL.md 和 `profiles/<平台>/<版本>.json` 列出原厂下载地址、文件名、大小及 SHA-256。安装脚本按该清单下载到包内 downloads，哈希不符立即停止，不接收近似版本。官网撤下旧版本或返回错误时，使用已有合法原厂文件并传入 `--package`，仍需通过同一哈希；不要从不明网盘下载或手改清单跳过校验。

下载、依赖、程序副本、用户配置与临时文件均放在解压目录内。确保有足够磁盘空间（建议为单版本预留至少 2 GB）；首次使用需要联网获取未提供的依赖。见 [Windows](INSTALL-WINDOWS.md) / [Linux](INSTALL-LINUX.md)。
