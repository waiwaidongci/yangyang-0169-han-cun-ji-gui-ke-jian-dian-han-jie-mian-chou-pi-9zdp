# 焊寸 · 机柜壳件点焊截面抽批

蓝屿机柜的 3 人质检组从点焊壳件中切段抽测。原来的整批抽法可能漏掉薄层区域，取走的破坏性试件偶尔也被误算可用，低值焊区与正常区不能分流。焊寸以局部焊区、实物序号及截面读数计算分区余料去向。

## 工作流程

1. 读取 CAB-DF 规格的 4.7 mm 模拟下限以及 50 张基线截面。
2. 用分位数回归计算 EDGE-A 与 EDGE-B 的 P20。
3. 审核员按低裕量区两张、一般区一张发抽样计划。
4. 切取按焊区注册的三个实物样券。漏掉低裕量区第二片时不能签发。
5. EDGE-A 的一片读数为 4.2 mm，按实见证隔离其余 4 件。
6. 签出物料去向，3 张已切样、4 只隔离和 4 只入仓合计 11。

## 启动

```sh
cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
```

网关从 `127.0.0.1:18568` 提供 API 和 [OpenAPI](http://localhost:18568/docs)。FastAPI 直连端口 19568，PostgreSQL 外部端口 18068。向 `/api/auth/login` 提交演示账号，后续使用 `Authorization: Bearer <token>`。用 `docker compose down` 停止并保留数据。

| 角色 | 演示账号 | 操作 |
|---|---|---|
| operator | operator@demo.local | 登记壳件和带实际序号的破坏性截面券 |
| reviewer | reviewer@demo.local | 发抽样计划，复核实测、隔离焊区并签发 |
| viewer | viewer@demo.local | 查看已签发的壳件去向卡 |

三组演示密码均为 `Demo-Repair-2026`。

| 模块 | 接口 |
|---|---|
| 规格与焊区 | operator /api/shell-lots，operator/reviewer /api/shell-specs/{code}/references |
| 模型抽批 | operator/reviewer /sampling-estimate，reviewer /sampling-plan |
| 截面实测和隔离 | operator POST /coupons，reviewer /section 与 /quarantine |
| 处理移交 | reviewer POST /routing-card，登录 GET |

## 计算口径

统一单位下以堆叠厚度、边距和搭接指标作标准化特征。对同壳件规格施加带轻度 L1 的 0.20 分位数线性回归，按留出 pinball loss 计算模型误差。低于目标值的焊区加抽一张，实测异常决定实际隔离，按该区是否隔离保留余件。

## 开发和配置

`backend/domain` 包含领域模块，`backend/migrations` 定义持久索引和约束，`backend/foundation` 管理 JWT、事务和工作进程队列。采用 Python 3.11、FastAPI、Pydantic、NumPy、SciPy 和 scikit-learn，PostgreSQL 16 持久化业务记录，Redis 7 提供登录限流和就绪探针，Nginx 提供纯 API 网关，独立 worker 执行模型。

独立开发在 backend 目录安装 `requirements.txt`，设置 `DATABASE_URL`、`REDIS_URL` 和 `JWT_SECRET`，运行 `uvicorn app:app` 及 `python -m worker`。worker 需要 `/var/lib/workbench` 写权限。Compose 的端口、项目名、密码、JWT 密钥及数据种子由 .env 的 `GATEWAY_PORT`、`BACKEND_PORT`、`DB_PORT`、`COMPOSE_PROJECT_NAME`、`DB_PASSWORD`、`JWT_SECRET`、`SEED_DEMO` 控制。共享环境需换密钥并禁用 demo seed。

角色定义位于 `foundation/auth.py` 与 `000_foundation.sql`。壳件批状态在 120_shell_lots.sql 与 lot_register.py、sampling_plan.py、routing_card.py。

使用非承重模拟机柜壳件及合成尺寸，不用于现场机械强度或承载判定。 许可证见 [LICENSE](LICENSE)。
