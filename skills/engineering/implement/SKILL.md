---
name: implement
description: "根据 spec 或一组 tickets 实施开发工作。"
disable-model-invocation: true
---

实现用户在 spec 或 tickets 中描述的工作。

如果用户传入 ticket 引用，从 issue tracker 获取该 ticket（以及它的 spec，如果有），并在开始前说明其标题。如果引用不明确，请询问。

在预先约定的 seam 处，尽可能调用 Skill 工具并传入 "tdd"。

定期运行类型检查，定期运行单个测试文件，最后完整运行一次测试套件。

完成后，将你的工作提交到当前分支。

然后调用 Skill 工具并传入 "code-review"，审查本次会话中产生的所有提交。将修复作为新的提交叠加在顶部。
