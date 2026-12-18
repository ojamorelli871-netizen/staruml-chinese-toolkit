# Linux 安装与使用

基础环境为已有 Ubuntu 24.04 x64 桌面或可用 WSLg，Python 3.10+、apt-get、dpkg-deb、fontconfig、GTK3/Vulkan 基础库。其他发行版、ARM 和无图形环境不视为 GUI 已验证。

1. 解压对应 `setup.zip` 到新的可写项目目录；WSL 不得放在 `/mnt/c/`。用 `cd` 进入该目录。
2. 执行 `bash install.sh`。原厂 DEB 按固定 SHA-256 校验；库和字体从已有 Ubuntu 软件源下载并解压到包内 dependencies，不使用 sudo，不安装系统字体。
3. 执行 `bash start.sh`。首次配置为空，使用你自己的原厂授权或合法试用；查看模式阻塞编辑时不能记为编辑通过。
4. 将模型、导出保存到 `workspace/linux/<版本>/sessions/manual/`，完成 [人工验收](VALIDATION.md)。

```text
python3 -B tools/bundle_entry.py verify
python3 -B tools/bundle_entry.py prepare
python3 -B tools/bundle_entry.py check
python3 -B tools/bundle_entry.py start
```

可在 prepare 后追加 `--package "已有合法原厂DEB路径"`，仍按清单校验。依赖缺失或源不可访问时按报错处理，不跳过检查。

V8 只转换明确的 JSON 显示字段、设置图形默认字体和浅色主题，程序二进制保持不变；部分原生属性、颜色选择及弹窗仍有英文。V8 PDF 中文标题使用项目内 WenQuanYi 兼容字体，生成时保留字体许可证。字体与模型不能从开发机副本拷贝来代替首次使用验证。

WSLg 的显示服务和系统日志由系统管理，项目路径限制不能保证 Linux/Windows 自身完全不写系统文件。
