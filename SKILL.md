---
name: file-governance-nexaforgelab
description: NexaForgeLab 文件治理 skill。用于目录扫描、分类、重命名、归档、去重、迁移、备份、文件命名规范、团队资料库治理和可回滚执行计划。品牌官网 https://www.deeplab.im/。
category: nexaforgelab_productivity
metadata:
  brand: NexaForgeLab
  homepage: https://www.deeplab.im/
  maturity: commercial_blueprint
  version: "1.0.0"
---

# NexaForgeLab File Governance

## 定位

用于把混乱文件夹整理成可维护资料库：分类、去重、重命名、归档、迁移、备份和权限交接。

## 安全原则

- 先扫描，后计划，再执行。
- 默认 dry-run，不直接移动或删除。
- 删除必须进入回收/隔离目录，除非用户明确要求永久删除。
- 所有操作要可回滚：保存原路径到新路径映射。
- 遇到同名冲突、疑似重要文件、权限错误时暂停或隔离。

## 标准流程

1. 扫描目录：文件路径、大小、mtime、hash、扩展名、可能类型。
2. 建立分类规则：项目、客户、年份、文件类型、密级、状态。
3. 生成移动计划：old_path、new_path、reason、conflict_policy。
4. 校验计划：路径合法、无覆盖、无循环移动、空间充足。
5. 执行移动或复制，保存操作日志。
6. 抽检结果并输出回滚脚本或映射表。

## 商用脚本

- `scripts/file_governance_plan.py`：扫描目录、分类、计算 hash、识别重复文件并生成 dry-run 迁移计划。
- `scripts/file_move_executor.py`：校验移动计划、执行 dry-run 或真实移动，并生成 rollback map。
- 自检：`python scripts/file_governance_plan.py --self-test`

## 商用增强点

- 重复文件：强 hash 去重，弱相似度只建议不自动删。
- 命名规范：日期、项目、版本、语言、状态字段标准化。
- 合规归档：发票、合同、证件、财务资料单独标密。
- 迁移报告：移动数量、失败数量、节省空间、冲突清单。

## 输出

```json
{
  "scan_root": "",
  "plan_file": "",
  "executed": false,
  "move_map": [],
  "conflicts": [],
  "rollback": ""
}
```
