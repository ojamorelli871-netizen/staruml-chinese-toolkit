# 贡献指南

先确认问题对应的精确版本、平台及发布包。报告原文、所在菜单或面板、复现步骤、预期中文、实际结果；截图应去除账号、许可证、个人路径和模型机密。

词库只接收实际 StarUML 界面和建模所需词条。不要添加通用大词典、翻译模型内部 ID 或修改授权逻辑。添加扩展文件或调整元数据时同步 `localization/original-interface/StarUML-ZH-CN/manifest.json`。

提交前运行：

```text
python -B tools/build_release.py
python -B tests/test_release.py
python -B -m unittest discover -s tests -p test_localization_update.py -v
```

功能更改须从新发布 ZIP、新配置开始验证，并分别记录自动结果和用户亲自验收。不要把 API 操作通过写成所有 GUI 功能通过。不要提交安装包、用户配置、令牌、授权文件、下载缓存或测试模型生成物。

更新适配器只能处理确认属于显示用途的字段。新的资源结构必须先增加拒绝路径与夹具测试；不得遍历替换命令 ID、参数、枚举值、字体名称或模型内容，也不得加入下载/更新 StarUML 的网络逻辑。

提交贡献即确认有权按本项目 MIT 许可证提供该贡献。
