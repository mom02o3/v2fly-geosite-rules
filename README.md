# V2Fly GeoSite 属性规则集

数据直接来自 v2fly/domain-list-community 的官方发布。`upstream-release.txt` 记录仓库内规则集的来源版本，`rule-set/` 中每条规则都有 sing-box JSON 和二进制 SRS 两种格式。 [V2Fly 发布页](https://github.com/v2fly/domain-list-community/releases)

| 规则集 | 文件 |
| --- | --- |
| `geolocation-!cn@cn` | [JSON](rule-set/geosite-geolocation-!cn%40cn.json) · [SRS](rule-set/geosite-geolocation-!cn%40cn.srs) |
| `geolocation-cn@!cn` | [JSON](rule-set/geosite-geolocation-cn%40!cn.json) · [SRS](rule-set/geosite-geolocation-cn%40!cn.srs) |

上游列表没有对应属性时会生成空规则集。上游将 `category-cn-expat` 指定为 `geolocation-cn@!cn` 的替代规则。 [上游迁移公告](https://github.com/v2fly/domain-list-community#notice)

## GitHub Actions 自动同步

将工作流所在的提交推送到 GitHub 仓库的默认分支。任务每天北京时间 13:17 查询 V2Fly 的最新发布。也可以在仓库的 **Actions → Sync V2Fly geosite rules → Run workflow** 选择默认分支手动运行。 [GitHub 定时运行说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

工作流下载并校验上游数据，用固定版本的 sing-box 编译规则。生成文件有变化时，使用内置 `GITHUB_TOKEN` 将更新和来源版本提交回默认分支。仓库需要允许 Actions 写入该分支。 [GitHub 工作流令牌说明](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)

## 重新生成

安装 Python 3、PyYAML 和 sing-box。脚本默认下载 `upstream-release.txt` 记录的 V2Fly 发布版本并校验 SHA-256。输出使用 sing-box 规则集版本 2，随仓库提交的 SRS 由 sing-box 1.14.7 编译。 [sing-box 安装说明](https://sing-box.sagernet.org/installation/package-manager/)

```sh
python3 -m pip install -r requirements.txt
python3 build.py
```

指定其他发布版本时用 `--release <版本号>`。已有 V2Fly 发布的 `dlc.dat_plain.yml` 时可用 `--input <路径>` 离线生成。sing-box 可执行文件可通过 `--sing-box <路径>` 指定。

生成的规则数据沿用 [V2Fly 的 MIT 许可证](LICENSE-V2FLY)。

