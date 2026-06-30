---
name: security-scan
description: 检测 Python 代码片段中的安全漏洞类型和严重度。
---

检测 6 类漏洞：SQL_INJECTION（Critical）—— 用户输入直接拼接进 SQL 字符串（f-string 或 + 拼接）；HARDCODED_SECRET（Critical）—— API key/password/token 等以字符串字面量硬编码；WEAK_CRYPTO（High）—— 使用 hashlib.md5/sha1 做密码哈希，或用 random.random()/random.choice() 生成安全随机数；PATH_TRAVERSAL（High）—— 用户输入直接构造文件路径无过滤；INSECURE_DESERIALIZE（Critical）—— 对用户数据使用 pickle.loads() 或 yaml.load()（无 SafeLoader）；COMMAND_INJECTION（Critical）—— 用户输入传入 subprocess(shell=True)、os.system() 或 eval()。输出每个漏洞的 type 和 severity，has_vulnerability 为 true 当且仅当漏洞列表非空。
