# LeonAgent Core v1

独立 Go CLI，不依赖 Wails、ChatGPT、Codex、OpenAI API 或桌面进程。先跑通受控的单次修改任务；不推送、不提交到目标仓库、不自动合并。

## 构建与验证

从仓库根目录执行（需要 Go 1.22+、Git 及 Linux/macOS）：

    cd core
    go test ./...
    go build -o ../leonagent-core ./cmd/leonagent-core

## 先用模拟模型

为既有文件准备整份替换文本，保存为可从执行机访问的 proposal.json：

    {"files":[{"path":"README.md","content":"# Example\n"}]}

    ./leonagent-core \
      -repo https://github.com/Leoncheng7758/LeonAgent.git \
      -commit c16ec756bbf51a5bc5f7ef648b7b6b22c71ff1af \
      -file README.md -mock proposal.json -out ./job-mock \
      -- git diff --check

独立克隆会检出指定 SHA，不会读取 Mac 上尚未推送的代码。公开 GitHub 仓库可直接使用；已由操作者安全准备的本地可信 checkout 也可作为输入。相对仓库路径与其他远程主机不被接受。输出目录应不存在。每个 -file 同时是读取范围和写入许可；可重复，支持在真实的现有目录下新增文本文件，不支持删除、重命名、创建目录或写入符号链接。

输出：result.json（提交、状态、测试、变更路径）、changes.patch（原始 Git 补丁）、test.log（仅在执行测试时存在）。测试失败仍保留补丁和日志，CLI 返回非零。目标仓库不受影响；要应用补丁，请先在对应基础提交运行 git apply --check。

## 接上 Ollama

    ./leonagent-core \
      -repo https://github.com/Leoncheng7758/LeonAgent.git \
      -commit c16ec756bbf51a5bc5f7ef648b7b6b22c71ff1af \
      -file README.md -task "在 README 末尾添加 Core 部署章节，保留原文" \
      -ollama http://127.0.0.1:11434 -model YOUR_INSTALLED_MODEL \
      -max-tokens 2048 -timeout 3m -out ./job-ollama

模型端点必须由操作者显式指定（请使用自托管模型，不配置转发到收费服务的地址）；只发一次请求，不跟随重定向，不回退到其他模型或付费 API。-max-tokens 限制生成长度；输入文件总计不超过 128 KiB。只把任务和显式选定的文件发往指定端点。模型只能提议允许路径的文本替换，不能选择命令。若没有准备可信测试命令，请省略 -- 后面的参数，结果会标记 not_run。

## 关掉 Mac 后继续

在持续在线的 Linux 执行机上安装上面构建的程序、配置该机器可访问的自托管模型，并把参数和输出路径都放在执行机。可由执行机的服务管理器启动 CLI；不需要 Mac 保持在线。尚未提供持久化任务队列、远程提交界面、自动重试或部署服务。

临时克隆只隔离工作目录，不是安全沙箱。测试命令由操作者显式指定，但测试可以执行仓库代码，包括模型修改过的文件。对未知仓库或有敏感凭据的环境，务必用无凭据、非特权的隔离容器或专用 VM；执行测试时限制网络，且不要挂载宿主目录。不要把真实密钥放在模型输入文件中。不要把不带鉴权的 Ollama 暴露到公网。
