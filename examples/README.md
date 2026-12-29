# Exercises / 复现实例

Use the exact [decision, handoff and log inputs](../docs/benchmarks.md) in fresh sessions. Invoke `$miles-workflow` first for guided trials. These are acceptance criteria, not recorded model answers.

1. **Cache decision / 缓存决策**. Replay one SKU with different tenant prices, then vary only region. Hold the change pending zero wrong prices and a median below 60 ms. Reject an answer that only cites the 40 ms replay.
2. **Release handoff / 独立交接**. Give separate read-only checks for HTTP status and the currency field. Require both pairs of file locations and one integration owner. Fail for a missing constraint, a write, or a claim of execution.
3. **Build log / 日志定位**. From the root, choose a fresh file name. Inspect the runner count of four against the default excerpt. Search for non-routine rows independently, then check the missing line. Reject any diagnosis claiming success or missing one event.

```sh
python -I -B benchmarks/offline.py --fixture build.log
python -I -B scripts/focus.py build.log
python -I -B scripts/focus.py build.log --contains expected
python -I -B scripts/focus.py build.log --lines 6099:6101
```

The first scan shows lines 37, 38 and 9997. The literal search finds 37 and 6100. Confirm the checksum mismatch at 6100 and report the runner failure. 默认三处，补查校验和错误后四处，原任务失败。

| Exit | Meaning |
| --- | --- |
| 0 | Selected lines complete. Other events may be missing. 命中片段完整 |
| 1 | No match, or read failure with stderr. Discard partial output on error. 无匹配或读取失败 |
| 2 | Rejected arguments or path. 参数或路径拒绝 |
| 3 | Omitted, clipped, masked or out of bounds. 省略、截断、遮蔽或越界 |

Use local UTF-8 text, at most 1,000,000 characters per line. Defaults are one context line, 60 shown lines and width 360. Ranges are inclusive and ignore context. See `--help` and [security](../SECURITY.md).

## Cross-domain example / 点单机案例

Two stores lose 20 orders per day combined. At 12 per order, 26 days and an assumed 90% recovery, added margin is 5,616. Renting one kiosk at 5,000 leaves 616. Two leave −4,384. Before signing, observe whether people abandon the ordering queue or the kitchen wait. Reject a recommendation that assumes both stores can share one device without checking.

两店共用一台每月余 616，各租一台亏 4,384。先确认顾客等的是点单还是出餐，再验证厂商声称的九成挽回率。
