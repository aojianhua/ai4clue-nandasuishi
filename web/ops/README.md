# 生产部署

部署脚本用于升级已配置的 Ubuntu 主机，执行前备份 SQLite 数据和现有配置。开发环境用仓库根目录的 Flask 命令即可。

1. 服务器使用 systemd、Nginx、curl、dig 和 Python 3。提前创建 `/opt/shizheng/site`，在 `/opt/shizheng/runtime` 建立虚拟环境，安装主依赖、Gunicorn 和支持 IP 证书的 Certbot。
2. 在服务器以 root 权限创建权限 0600 的 `/etc/shizheng.env`，写入独立的 `REVIEW_SECRET=...`。在 `/etc/shizheng-domain.env` 分两行配置 `SITE_DOMAIN=example.org` 与 `SITE_IP=服务器公网IPv4`。请勿把这些配置提交到 Git。
3. 现有配置兼容旧 IP 站点。模板要求事先在 `/etc/shizheng-acme/live/shizheng/` 配好 IP 证书和私钥，启用指向 `/etc/nginx/sites-available/shizheng.conf` 的 Nginx 站点链接。检查默认 HTTPS 虚拟主机冲突。只使用域名的独立部署可自行反代 `127.0.0.1:18497` 并自行管理证书，覆盖客户端传入的 Host 和 X-Real-IP。
4. 使用内置证书流程时，为 HTTP-01 准备 `/var/www/shizheng-acme`，为 Certbot 准备 `/var/lib/shizheng-cert`、`/etc/shizheng-acme` 和 `/var/log/shizheng-cert`。开放 80 与 443 端口。根域名和 www 仅设置指向本站的 A 记录。脚本会同意 ACME 服务条款并采用无邮件注册，启用前请检查配置。
5. 在项目根目录运行 `python web/ops/deploy.py user@host`。使用本机 OpenSSH 配置，远端账号需要非交互 sudo 权限。更新脚本会替换站点文件及相关 systemd 单元，并重启应用。可用 `--lite` 略过文档等大文件。

用 `systemctl status shizheng` 检查服务，用 `journalctl -u shizheng-domain.service` 查看签发状态。域名就绪后首次签发计时器退出，`shizheng-cert.timer` 继续负责续期。数据库位于 `/var/lib/shizheng/archive.db`，使用 SQLite 在线备份接口备份，勿单独复制正在写入的主文件。
