# 对插件的改动

`main.py` 的 `_main()` 开头加了三行调用（其余代码未改）：

```diff
     async def _main(self):
         home, settings = decky.DECKY_USER_HOME, decky.DECKY_PLUGIN_SETTINGS_DIR
+        # 首次加载时补齐 NPU 超分/补帧需要的系统件（自定义守护进程、开机补启 unit、线程数 drop-in）
+        try:
+            import bootstrap
+            bootstrap.ensure_system(decky.logger.info, decky.logger.error)
+        except Exception as e:  # noqa: BLE001
+            decky.logger.error(f"bootstrap: {e}")
```

`bootstrap.py` 见同目录，随插件放到 `py_modules/bootstrap.py`。
