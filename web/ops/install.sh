set -eu
cd /opt/shizheng/site
getent passwd shizheng >/dev/null || sudo useradd -r -s /usr/sbin/nologin -d /var/lib/shizheng shizheng
sudo install -d -m 700 -o shizheng -g shizheng /var/lib/shizheng
sudo install -m 644 ops/*.service ops/*.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable shizheng.service shizheng-cert.timer
sudo systemctl restart shizheng.service
sudo systemctl start shizheng-cert.timer
sleep 2
curl -fsS http://127.0.0.1:18497/api/v1/stats
sudo systemctl enable --now shizheng-domain.timer
sudo systemctl start shizheng-domain.service
sudo nginx -t
sleep 1
. /etc/shizheng-domain.env
curl -fsS "https://$SITE_IP/api/v1/stats"
sudo systemctl list-timers shizheng-cert.timer shizheng-domain.timer --no-pager
