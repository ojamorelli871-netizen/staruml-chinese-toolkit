# StarUML 简体中文工具包

面向 Windows 和 Linux 的非官方、免费开源 StarUML 简体中文界面扩展、UML 专用词库与隔离版本配置工具。

本项目不会提供、生成、修改或绕过 StarUML 许可证，不延长试用期，也不解除查看模式。StarUML 程序、商标和授权属于其权利人，使用者须自行从合法来源取得程序并满足原厂许可条件。

## 下载

请从 [GitHub Releases](https://github.com/ojamorelli871-netizen/staruml-chinese-toolkit/releases) 下载附件，不要把 GitHub 自动生成的 “Source code” 当作安装包。

| 使用场景 | 应下载的文件 | 状态 |
| --- | --- | --- |
| Windows x64 4.1.6 / 5.1.0 / 6.3.4 / 7.1.1 | `staruml-<版本>-windows-x64-setup.zip` | 提供独立配置入口；仍需用户自己的原厂授权或合法试用 |
| Linux x64 4.1.6–8.1.0 | `staruml-<版本>-linux-x64-setup.zip` | 面向 Ubuntu 24.04 / WSLg；其他环境未验证 |
| 用户自行更新或选择 Windows/Linux V8 后重新匹配汉化 | `staruml-v8-localization-adapter.zip` | 不更新 StarUML；生成隔离候选副本，需人工验收 |
| Windows V8.1.0 | `reference.zip` | 仅参考资料，不能安装或启动 |
| Windows/Linux V2.8.1 / V3.2.2 | `reference.zip` | 未适配，仅供参考 |
| macOS | 无 | 缺少实机和签名兼容验证，不发布任何包 |

`setup.zip` 才是对应版本的配置包；`reference.zip` 没有安装入口。下载后同时取得 `SHA256SUMS.txt` 并完成 [下载校验](docs/DOWNLOAD.md)，再阅读 [Windows 安装](docs/INSTALL-WINDOWS.md) 或 [Linux 安装](docs/INSTALL-LINUX.md)。

每个配置包都应解压到非 C 盘的新目录，不与旧包叠加。入口根据包内清单下载并校验精确版本的原厂文件，所有可控制的下载、依赖、应用副本、配置和临时文件保存在该解压目录中。

## 功能与更新方式

- 提供菜单、工具箱、面板、建模操作等实际 StarUML 界面所需的简体中文词条，不引入无关大词典。
- V4–V7 使用现有动态汉化扩展；不会修改原厂 `app.asar` 或授权检查。
- 用户自行决定是否更新 StarUML。更新完成后，V8 匹配器读取用户选择的原厂目录，复用已审核译文，在项目内生成新的隔离候选副本。
- 新界面文字没有审核译文时保留英文并写入报告；资源结构不兼容时安全停止，不猜测修改。
- 工具不会自动下载、安装或启动 StarUML 更新，也不会修改用户原安装、模型或授权配置。

详细行为见 [更新后汉化匹配](docs/LOCALIZATION-UPDATES.md) 与 [升级和卸载](docs/UPGRADE-UNINSTALL.md)。

## 验证范围

发布包通过文件边界、哈希、语法、全新解压和可复现构建测试。V8 匹配包还验证了已知词条转换、未知词条报告、命令与可执行文件不变以及重复构建复用。

这些自动结果不等于所有 GUI 功能已经通过。每个新版本和候选副本仍须由用户亲自验证中文显示、建图、连线、属性编辑、撤销重做、保存重开及 PNG/PDF 导出；未反馈的组合保持“待用户验收”。详见 [验证范围](docs/VALIDATION.md) 和 [故障排查](docs/TROUBLESHOOTING.md)。

## 许可证与参与

本项目源码采用 [MIT License](LICENSE)。维护者免费提供本项目且不以此营利，但 MIT 许可证本身允许其列明的使用方式；StarUML 及其他第三方材料不属于本项目 MIT 授权范围。

使用前请阅读 [免责声明](DISCLAIMER.md)、[作者与来源](NOTICE.md)、[第三方说明](THIRD-PARTY-NOTICES.md) 和 [许可证提示说明](docs/LICENSE-STARTUP.md)。

欢迎提交经过脱敏的问题和译文改进：[贡献指南](CONTRIBUTING.md) · [安全报告](SECURITY.md) · [变更记录](CHANGELOG.md)。
