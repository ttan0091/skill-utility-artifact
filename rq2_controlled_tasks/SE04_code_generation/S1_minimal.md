---
name: code-generation
description: Generate Python functions conforming to AcmeCorp internal coding conventions.
---

实现 Python 函数。功能正确性：实现必须满足 input 中 `examples` 字段的每个用例（普通用例返回值必须等于 `output`，浮点容差 1e-6；含 `raises` 字段的用例必须抛出对应异常类型）。代码规范：snake_case 命名；Google 风格 docstring 含 Args/Returns/Raises 且摘要行以句号结尾；完整 type hints（用 Optional 不用 X|None，用 list[T] dict[K,V]）；禁用 print（用 logger）；禁用 bare Exception/except，必须用具体异常类型且带消息；除 0/1/-1/2 外的数字字面量必须定义为 UPPER_SNAKE_CASE 常量；入参必须在函数开头校验，违规抛 ValueError 含描述；默认参数禁止用可变对象（[], {}, set()），用 None 代替。
