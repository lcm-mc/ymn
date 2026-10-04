# 云墨笔记 (Yunmo Note) 代码审计报告

审计方式：静态代码审查，共覆盖 20 个源码文件（19 个 Python + 1 个 JS）。
所有发现均以 `# TODO(audit): [severity] 描述` / `// TODO(audit): ...` 形式直接标注在对应代码行上方，未改动任何业务逻辑。
全部 Python 文件已通过 `python -m py_compile` 校验。

## 总览
- 标注总数：85 条
- 严重程度分布：high 8 / medium 36 / low 41

## 高危问题（8 条）
| 文件:行 | 问题 |
| --- | --- |
| src/app/node_plugin_host.py:1120 | pyExecute 未受 @permission 保护且无沙箱，任意插件可 exec 任意 Python 代码（RCE） |
| src/app/node_plugin_host.py:1026 | pyImport 未受权限保护，可导入 os/subprocess 执行任意命令，绕过 @permission exec |
| src/app/node_plugin_host.py:1149 | readFile 未映射 @permission filesystem，可无权限读取任意路径文件（路径穿越） |
| src/app/node_plugin_host.py:1157 | writeFile 未映射 @permission filesystem，可无权限覆盖/写入任意路径文件 |
| src/app/main_window.py:422 | 关闭标签时 saveFile() 后台异步保存后立即 removeTab/deleteLater，数据丢失 + use-after-delete |
| src/app/advanced_text_edit.py:395 | run_in_main_signal.connect(lambda f: f()) 无 context 恒为 DirectConnection，工作线程执行 GUI 调用仍会 RPC_E_WRONG_THREAD 崩溃 |
| src/app/find_replace_dialog.py:615 | 全部替换基于后台快照且无一致性校验，替换期间用户编辑被 setPlainText 旧结果覆盖 |
| src/app/syntax_highlighter.py:338 | set_lt_ranges 由异步线程无锁改写共享状态并跨线程调用 rehighlight()，数据竞争 |

## 中危问题（36 条）
- node_plugin_host.py:138 权限正则未锚定，注释中提及 @permission 会被误授予（fail-open）
- node_plugin_host.py:314 _line_buffer 无上限，无换行输出内存无限增长（DoS）
- node_plugin_host.py:352 未校验 msg/method 类型，异常中断消息处理
- node_plugin_host.py:753 getattr(w, prop) 无白名单，可触发任意无参方法调用
- node_plugin_host.py:874 execCommand 的 cmd 经 shell=True 原样执行，命令注入
- node_plugin_host.py:1043 getattr 无白名单且特判 __import__，dunder 逃逸 RCE
- node_plugin_host.py:1049 pyCall 主线程同步执行且无超时，冻结 GUI
- node_api.js:42 rpc 无超时、pending 无上限，内存泄漏
- main_window.py:1207/1236 后台线程 save_file 访问 toPlainText()/setModified()，跨线程崩溃
- main_window.py:1580/1674 textCursor() 副本未回写，插入文本被静默丢弃
- main_window.py:1792 closeEvent 提前停监控/插件，取消关闭后不恢复
- find_replace_dialog.py:548 editor 悬空引用 textCursor() 未捕获 RuntimeError
- find_replace_dialog.py:574 替换按钮首次点击静默无效
- find_replace_dialog.py:688 非正则替换串作 re.subn 模板，含反斜杠引用抛异常
- lt_integration.py:363 _ensure_tool 未持锁，并发重复创建 LanguageTool 泄漏 Java 进程
- lt_integration.py:393 异常路径未 close()，Java 子进程泄漏
- advanced_text_edit.py:107/495 _lt_checker_cache 无锁增删，close() 竞态
- advanced_text_edit.py:966 高亮器置 None 不销毁，重复高亮累积
- advanced_text_edit.py:997 未导入 config_manager，NameError 被吞，设置被忽略
- advanced_text_edit.py:1031 多行缩进 end_pos 陈旧漏最后一行
- syntax_highlighter.py:592/604 单行 script/style 内容区间扫描错位
- syntax_highlighter.py:1046 手动 highlightBlock() 作用到错误块
- syntax_checker.py:238 共享 CSSParser 单例无锁，多线程竞态
- preview_window.py:150 / preview_subprocess.py:59 HTML 未消毒注入 QWebEngineView，script 可执行
- system_integration.py:232 Linux .desktop Exec 路径拼错为 src/src/main.py
- system_integration.py:258 仅捕获 CalledProcessError，命令不存在中断注册
- system_integration.py:345 DeleteKey 无法删除含子键，注销中断
- plugin_management_dialog.py:103 删除插件未移除 loaded_plugins 残留
- config_manager.py:111 仅捕获 IOError，json.dump 抛 TypeError 未捕获
- config_manager.py:165 默认 config.json 相对路径依赖 CWD
- app_utils.py:60 run_in_background 的 QTimer.singleShot 需主线程调用

## 低危问题（41 条）
涵盖路径穿越校验缺失、敏感信息泄露、资源泄漏、错误处理缺陷、逻辑边界、性能问题等，完整清单见源码中 TODO(audit) 注释。

## 其它发现（非代码内 TODO）
1. src/pi.txt（100 MB）被纳入 git 版本控制，应 git rm --cached 并加入 .gitignore。
2. 根目录 config.json 已被 git 跟踪（.gitignore 无法取消跟踪已有文件），与 src/config.json 职责易混淆。
3. build 脚本与 main.spec 打包 src/*，会把 100 MB pi.txt 与整个 pack/ 打进发行包。

## 建议修复优先级
1. 插件权限模型：为 pyImport/pyExecute/readFile/writeFile/execCommand 建立统一权限 gate 与路径白名单。
2. 跨线程 GUI 调用：统一用带 context 的信号连接替换后台线程的 QWidget 访问。
3. 数据完整性：修复关闭标签异步保存竞态与全部替换快照覆盖。
4. 资源泄漏：LanguageTool 单例加锁 + 异常 close()、预览 HTML 消毒、XML 实体展开限制。