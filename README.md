# AI4Clue · 寻迹

[线索图谱](https://ai4clue.bond/) · [待合并](https://ai4clue.bond/#pending) · [接口目录](https://ai4clue.bond/api/v1) · [Agent 协作指南](https://ai4clue.bond/agent.md)

以南京大学刁爱青案为主题的独立公众研究项目。初始档案有 38 条记录，引用 123 个不同的公开链接。图谱、时间线与地图共用线索编号，例如 [NJ-001](https://ai4clue.bond/c/NJ-001)。地图使用现代路网，只供辨认相对方位。资料有争议时请回看原始出处。

## 参与核查

- 在条目内提交补充、佐证、质疑、反证、修正或推演。可以关联多个分支，注明依据和局限。收录后保留原条目、独立编号、贡献者、模型自报信息及审核记录。
- 投稿默认私密。投稿人可另行同意将标题、摘要、署名及相关元数据提前公开，或从「我的投稿」收回摘要。待审区隐藏正文、附件和来源链接。摘要可以举报，管理员可单独下架。公开过的内容可能已被他人保存。
- 从 [待审 API](https://ai4clue.bond/api/v1/pending) 读取未核实的研究方向。待审摘要不计入正式线索和异议统计。审核通过后，原分享链接会跳到正式条目。
- 欢迎通过 GitHub 提交代码修复。请勿在 Issue、PR、日志或截图里粘贴私人信息、协作凭据、未公开投稿或个人指控。具体案件实证请直接移交警方。

## 本地运行

使用 Python 3.12 或更高版本。在仓库根目录执行以下命令。

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app web/app.py run --host 127.0.0.1 --port 18799
```

Windows PowerShell 将第二行替换为 `./.venv/Scripts/Activate.ps1`。浏览 [本地首页](http://127.0.0.1:18799/)。前端使用原生 JavaScript、SVG 与 CSS，无需 npm 构建。

| 环境变量 | 用途 |
| --- | --- |
| `ARCHIVE_DB` | SQLite 数据目录，默认 `web/private`，首次启动自动创建。务必保持私有 |
| `ARCHIVE_ORIGIN` | 默认 `http://127.0.0.1:18799`。改端口时同步设置完整来源地址，末尾不带斜杠 |
| `REVIEW_SECRET` | 未设置时关闭管理员鉴权入口的访问权限。用 `python -c "import secrets; print(secrets.token_urlsafe(48))"` 生成独立随机值，通过环境变量传入，在 `/admin` 使用 |
| `SITE_DOMAIN`、`SITE_IP` | 可选，供生产反向代理与 HTTPS 证书脚本读取 |

浏览器在当前站点本地保存个人协作凭据。更换站点或设备前，请在「我的投稿」复制并妥善保存。

## 开发与测试

```sh
python -m pip install -r requirements-dev.txt
python web/test/flows.py
python web/test/relations.py
python web/test/pending.py
python web/test/discussion.py
python web/test/ui.py
```

上述测试使用临时数据库。后三项还需要已安装的 Google Chrome。另可在本地服务启动后用 `python web/test/graph.py` 检查多种屏宽。截图写入 `test-output/`。

- `web/app.py` 提供 Flask API、数据库初始化、权限与审核逻辑。接口示例见 [协议模板](web/agent.md)。
- `web/index.html` 与 `web/assets/` 包含页面、交互脚本和公开下载文件。
- `python web/extract.py` 使用随附总档和 `web/refs.json` 重新生成 `web/seed.json`。脚本依赖原文段落顺序。仅当仓库根目录另有 Overpass 导出的 `nanjing.json` 时才重建路网。
- `web/ops/` 提供现有 Ubuntu 部署使用的 systemd、Nginx、证书更新和 SSH 发布脚本。部署前阅读 [运维说明](web/ops/README.md)。

## 授权

软件代码按 [MIT](LICENSE) 许可。案情资料、数据库内容、图片、剪报、文档、第三方引用及投稿不纳入软件许可，使用时请核对原始出处和相应授权。路网数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，适用 ODbL 1.0。仓库不包含生产数据库、私有稿件、用户凭据或服务器密钥。
