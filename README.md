# SRS Demo — 基于 SRS 的私有直播Demo

配套前端示例可参见 [HydrogenE7 个人主页](https://www.hz2016.com)：基于 XGPlayer 的播放页，开播时页头会显示「LIVE 进行中」并出现直播源入口，弹窗内支持切换分辨率（原画 / 1080p60 / 1080p30 / 720p30 / 540p30）与拉流协议（HLS / FLV / WebRTC / TCPRTC）。

当然仅有在开播时候才会出现，感兴趣的小伙伴可以把H5源码拉下来看看。

![开播示意图](./image/1.jpg)

![播放器示意图](./image/2.jpg)

使用 [SRS](https://github.com/ossrs/srs) + Nginx + HTTP Hooks 搭建的直播推流/拉流示例，支持 RTMP、HTTP-FLV、HLS、WebRTC，多分辨率转码，以及推流鉴权。

---

## ⚠️ 部署前必读

### 1. 修改所有用户名与密码（占位符）

**本仓库中所有与账号、密码、域名、密钥相关的内容均已改为占位符，部署前必须全部替换为你自己的值，切勿直接使用示例或默认值。**

| 位置 | 占位符 | 说明 |
|------|--------|------|
| **srs.conf** | `YOUR_HTTP_API_USERNAME` | HTTP API Basic 认证用户名（如控制台、API 调用） |
| **srs.conf** | `YOUR_HTTP_API_PASSWORD` | HTTP API Basic 认证密码 |
| **nginx.conf** | `YOUR_DOMAIN` | 对外访问的域名（如 `sh.your-domain.com`），需与证书域名一致 |
| **env.example → .env** | `SRS_DOMAIN` | 与 nginx 的 `YOUR_DOMAIN` 保持一致 |
| **env.example → .env** | `SRS_HOOKS_SECRET` | 推流鉴权密钥，推流 URL 的 param 或 stream 中需包含此密钥才会允许推流 |
| **env.example → .env** | `TLS_CERT_DIR` | 服务器上 TLS 证书所在目录（见下方 HTTPS 证书） |

### 2. 生成并配置 HTTPS 证书

**HTTPS 为必选项**：Nginx 对外提供 443（映射到宿主机 2443），SRS 的 WebRTC 等能力依赖 HTTPS。

- **推荐：Let's Encrypt**

  ```bash
  # 使用 certbot 示例（需先安装 certbot）
  sudo certbot certonly --standalone -d sh.your-domain.com
  # 证书一般在：/etc/letsencrypt/live/your-domain.com/fullchain.pem 与 privkey.pem
  ```

  若使用 Let's Encrypt，`TLS_CERT_DIR` 填证书所在目录，且目录内需有：
  - 证书链：`fullchain.pem`
  - 私钥：本示例中挂载为 `key.pem`，若实际是 `privkey.pem`，请在 `docker-compose.yaml` 中把 `key.pem` 改为 `privkey.pem` 或做软链接。

- **自签名证书（仅测试用）**

  ```bash
  mkdir -p /root/tls/your-domain.com
  openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout /root/tls/your-domain.com/key.pem \
    -out /root/tls/your-domain.com/fullchain.pem \
    -subj "/CN=sh.your-domain.com"
  ```

部署时确保 `TLS_CERT_DIR` 指向上述目录，且容器内挂载路径与 `docker-compose.yaml` 中一致。

---

## 目录与组件

- **srs**：流媒体服务（RTMP/WebRTC/HLS/HTTP-FLV、转码、HTTP API）
- **nginx**：HTTPS 反向代理，对外 2443 → 容器内 443
- **hooks**：HTTP 回调服务，用于推流鉴权（on_publish 等）

---

## 快速开始

1. **复制环境变量并修改**

   ```bash
   cp env.example .env
   # 编辑 .env：填写 TLS_CERT_DIR、SRS_DOMAIN、SRS_HOOKS_SECRET
   ```

2. **修改配置文件中的占位符**

   - `srs.conf`：将 `YOUR_HTTP_API_USERNAME`、`YOUR_HTTP_API_PASSWORD` 改为你的 HTTP API 账号密码。
   - `nginx.conf`：将 `YOUR_DOMAIN` 改为你的域名（与证书和 `SRS_DOMAIN` 一致）。

3. **准备证书目录**

   - 确保已在服务器上生成 HTTPS 证书（见上文）。
   - 确保 `TLS_CERT_DIR` 指向的目录下存在 `fullchain.pem` 和 `key.pem`（或按需修改 compose 中的文件名）。

4. **启动**

   ```bash
   docker compose up -d
   ```

5. **推流示例（需在 URL 中带上你的鉴权密钥）**

   - RTMP：`rtmp://YOUR_DOMAIN/live/livestream?secure=你的SRS_HOOKS_SECRET`
   - WebRTC WHIP：`https://YOUR_DOMAIN:2443/rtc/v1/whip/?app=live&stream=livestream&secure=你的SRS_HOOKS_SECRET`

   请将 `你的SRS_HOOKS_SECRET` 替换为 `.env` 中配置的 `SRS_HOOKS_SECRET`。

---

## 端口说明

| 端口 | 说明 |
|------|------|
| 1935 | RTMP |
| 2443 | HTTPS（Nginx，对外） |
| 8000 | WebRTC (UDP/TCP) |
| 10080/udp | SRT |
| 5060/udp | SIP |

---

## 环境变量汇总（.env）

| 变量 | 说明 |
|------|------|
| `TLS_CERT_DIR` | TLS 证书目录（含 fullchain.pem、key.pem） |
| `SRS_DOMAIN` | SRS 对外域名，与 nginx `server_name` 一致 |
| `SRS_HOOKS_SECRET` | 推流鉴权密钥，推流 URL 中需包含 |

---

## 安全提醒

- 所有占位符（用户名、密码、域名、密钥）必须改为你自己的一套，并定期更换敏感信息。
- 务必使用 HTTPS，并确保证书有效、域名解析正确。
- 生产环境建议限制防火墙端口、使用强密码与长随机密钥。
