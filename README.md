# V2Fly GeoSite 属性规则集

数据直接来自 v2fly/domain-list-community 的发布版本 `20261205032744`。`rule-set/` 中每条规则都有 sing-box JSON 和二进制 SRS 两种格式。 [V2Fly 发布页](https://github.com/v2fly/domain-list-community/releases/tag/20261205032744)

| 规则集 | 上游匹配条目 | 文件 |
| --- | ---: | --- |
| `geolocation-!cn@cn` | 1125 | [JSON](rule-set/geosite-geolocation-!cn%40cn.json) · [SRS](rule-set/geosite-geolocation-!cn%40cn.srs) |
| `geolocation-cn@!cn` | 0 | [JSON](rule-set/geosite-geolocation-cn%40!cn.json) · [SRS](rule-set/geosite-geolocation-cn%40!cn.srs) |

空规则集不会命中任何域名。上游将 `category-cn-expat` 指定为 `geolocation-cn@!cn` 的替代规则。 [上游迁移公告](https://github.com/v2fly/domain-list-community#notice)

## 重新生成

安装 Python 3、PyYAML 和 sing-box。脚本默认下载上表使用的 V2Fly 发布版本并校验 SHA-256。输出使用 sing-box 规则集版本 2，随仓库提交的 SRS 由 sing-box 1.14.7 编译。 [sing-box 安装说明](https://sing-box.sagernet.org/installation/package-manager/)

```sh
python3 -m pip install -r requirements.txt
python3 build.py
```

指定其他发布版本时用 `--release <版本号>`。已有 V2Fly 发布的 `dlc.dat_plain.yml` 时可用 `--input <路径>` 离线生成。sing-box 可执行文件可通过 `--sing-box <路径>` 指定。

生成的规则数据沿用 [V2Fly 的 MIT 许可证](LICENSE-V2FLY)。

