# Windows 安装与使用

适用 x64 的 4.1.6、5.1.0、6.3.4、7.1.1；Windows 8.1.0 参考包因路径隔离未确认不提供启动。先阅读根目录免责声明。

1. 将对应 `setup.zip` 解压到非 C 盘的新目录（路径可含空格），不叠加旧包，不放到链接或目录联接中。
2. 准备已有 Python 3.10+（`py -3 --version` 或 `python --version`），以及官网下载的 7-Zip。将配套 `7z.exe`、`7z.dll` 放入包内 `dependencies/7zip/`。包不安装系统组件。
3. 双击 `install.cmd`。入口检查包内文件，下载并校验精确原厂包、解压程序、安装中文扩展。不会在原安装目录部署。
4. 成功后双击 `start.cmd`。使用原厂授权界面和你自己的合法授权，或厂商提供的试用；若仅能查看，先完成原厂授权再测试编辑。项目不提供许可证。
5. 在此窗口建图、连线、保存重开、撤销重做、检查中文、导出 PNG/PDF。保存到包内 `workspace/windows/<版本>/sessions/manual/`。结果按 [验证说明](VALIDATION.md) 记录。

命令行与双击使用相同入口：

```text
py -3 -B tools/bundle_entry.py verify
py -3 -B tools/bundle_entry.py prepare
py -3 -B tools/bundle_entry.py check
py -3 -B tools/bundle_entry.py start
```

已有原厂文件时，在 prepare 后加 `--package "原厂文件路径"`；已有 7-Zip 时可加 `--seven-zip "7z.exe路径"`。这些是只读输入，仍保留原厂哈希校验。全部生成文件位于解压目录。

不要使用桌面原快捷方式验收此包；该快捷方式仍指向原安装版。人工配置与自动配置独立，用户的原项目和已有授权不会自动迁入。应用负载 `app.asar` 不被此工具修改；4.1.6 的中文扩展仅在 PDF 导出时使用原应用的 Unicode 文字绘制接口修正中文图名，保留原厂水印和授权逻辑；其他版本不启用此修正。
